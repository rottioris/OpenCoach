import json
import sqlite3
import unittest
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

from tools import science as s


XML = b"""<PubmedArticleSet><PubmedArticle>
<MedlineCitation><PMID>12345</PMID><Article><ArticleTitle>Sample trial</ArticleTitle>
<Journal><JournalIssue><PubDate><Year>2021</Year></PubDate></JournalIssue></Journal>
<AuthorList><Author><LastName>Test</LastName></Author></AuthorList>
</Article><CommentsCorrectionsList><CommentsCorrections RefType="RetractionIn">
<PMID>98765</PMID></CommentsCorrections></CommentsCorrectionsList></MedlineCitation>
<PubmedData><ArticleIdList><ArticleId IdType="doi">10.1234/Test</ArticleId>
</ArticleIdList></PubmedData></PubmedArticle></PubmedArticleSet>"""


class Science(unittest.TestCase):
    def setUp(self):
        self.db = s.initialize(sqlite3.connect(':memory:'))
        self.addCleanup(self.db.close)
        self.topic = next(iter(s.TOPICS))
        self.calls = []

    def fetch(self, url):
        self.calls.append(url)
        if 'esearch' in url:
            return b'{"esearchresult":{"idlist":["12345"]}}'
        if 'efetch' in url:
            return XML
        result = [{'title':'Sample trial.', 'pmid':'12345','doi':'10.1234/test','pubYear':'2021'},
                  {'title':'Second trial', 'pmid':'23456','pubYear':'2025'}]
        return json.dumps({'resultList':{'result':result}}).encode()

    def test_inbox(self):
        self.assertEqual(s.search(self.db,self.topic,self.fetch,now=1000), [])
        self.assertEqual(len(self.calls),3)
        self.assertEqual(parse_qs(urlsplit(self.calls[1]).query)['id'],['12345'])
        rows=s.inbox(self.db)
        self.assertEqual(len(rows),2)
        item=next(r for r in rows if r['pmid']=='12345')
        self.assertEqual(item['doi'],'10.1234/test')
        self.assertIn('PubMed',item['sources'])
        self.assertIn('Europe PMC',item['sources'])
        self.assertIn('Retracción', item['alerts'])
        self.assertIn('98765', item['alerts'])
        s.review(self.db,item['id'],{'Contexto':'Conservador'})
        s.search(self.db,self.topic,self.fetch,now=1001)
        self.assertEqual(len(self.calls),3)
        s.search(self.db,self.topic,self.fetch,now=100000)
        self.assertEqual(len(self.calls),6)
        rows=s.inbox(self.db)
        self.assertEqual(len(rows),2)
        self.assertEqual(next(r for r in rows if r['pmid']=='12345')['review']['Contexto'],'Conservador')

    def test_doi_and_title(self):
        rows=[{'title':'Synthetic study', 'pubYear':'2023','doi':'10.2345/X'},
              {'title':'Another title','doi':'https://doi.org/10.2345/x','pmid':'23456'},
              {'title':'Synthetic study.', 'pubYear':'2023'},
              {'title':'Synthetic study.', 'pubYear':'2024','pmid':'789','pubTypeList':{'pubType':['Published Erratum']}}]
        for row in rows:
            s.store(self.db,s.europe(row),self.topic,100)
        items = s.inbox(self.db)
        self.assertEqual(len(items),2)
        self.assertTrue(any('Corrección' in r['alerts'] for r in items))
        self.assertTrue(any(r['pmid']=='23456' for r in items))

    def test_privacy_and_xml(self):
        with self.assertRaises(ValueError):
            s.search(self.db,'Texto clínico',self.fetch)
        self.assertFalse(self.calls)
        with self.assertRaises(ValueError):
            s.pubmed(b'<!DOCTYPE x [<!ENTITY x "abc">]><x>&x;</x>')
        with self.assertRaises(ValueError):
            s.europe({'title':'Invalid','pmid':'file://bad'})

    def test_partial_results_and_rate_limit(self):
        def limited(url):
            if 'esearch' in url:
                self.calls.append(url)
                raise HTTPError(url,429,'quota',{'Retry-After':'100'},None)
            return self.fetch(url)
        messages=s.search(self.db,self.topic,limited,now=500)
        self.assertIn('429',' '.join(messages))
        self.assertEqual(len(s.inbox(self.db)),2)
        s.search(self.db,self.topic,limited,now=505)
        self.assertEqual(len(self.calls),2)

    def test_optional_update(self):
        self.assertFalse(s.due(self.db,864000))
        s.schedule(self.db,self.topic)
        self.assertEqual(s.due(self.db,864000), self.topic)
        s.search(self.db,self.topic,self.fetch,now=864000)
        self.assertFalse(s.due(self.db,864001))
        self.assertEqual(s.due(self.db,864000+8*86400), self.topic)
        s.schedule(self.db,'')
        self.assertFalse(s.due(self.db,864000+8*86400))

    def test_display_record(self):
        from tools.science_ui import describe, link
        s.search(self.db, self.topic, self.fetch)
        row=next(r for r in s.inbox(self.db) if r['pmid']=='12345')
        self.assertIn('98765',describe(row))
        self.assertIn('Metadatos',describe(row))
        self.assertEqual(link(row),'https://pubmed.ncbi.nlm.nih.gov/12345/')
