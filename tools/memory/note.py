from check import rpc
import sys

key,description=sys.argv[1:3]
if key not in rpc('notes','memory_recall',query=key):
    rpc('notes','memory_save',content=key+' '+description)
if key not in rpc('notes','memory_recall',query=key): raise SystemExit('No verificado')
print('Nota recuperada',key)
