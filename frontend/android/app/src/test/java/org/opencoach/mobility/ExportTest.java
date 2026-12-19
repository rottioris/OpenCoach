package org.opencoach.mobility;

import static org.junit.Assert.*;
import org.junit.Test;

public class ExportTest {
    @Test public void allowsOnlySafeBaseNames() {
        for (String extension : new String[]{"ocplan", "ocbackup", "ocreport", "oclink"}) {
            assertTrue(OpenCoachFiles.valid("open." + extension, "YQ=="));
        }
        for (String path : new String[]{"alias.ocplan", "open.json", "../plan.ocplan", "a.b.exe", "plan.pdf", "", "/p.ocreport"}) {
            assertFalse(OpenCoachFiles.valid(path, "YQ=="));
        }
    }

    @Test public void refusesEmptyAndUnboundedInput() {
        assertFalse(OpenCoachFiles.valid("open.oclink", null));
        assertFalse(OpenCoachFiles.valid("open.oclink", ""));
        assertFalse(OpenCoachFiles.valid("open.oclink", "YQ==".repeat(1500000)));
    }
}
