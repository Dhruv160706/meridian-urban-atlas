import json
import unittest
from common import call, get, write

class SourcesAndPersonalLibraryTests(unittest.TestCase):
    def test_source_catalog_search_review_and_filters(self):
        catalog=get("/api/planning-sources")
        summary=get("/api/summary")
        self.assertEqual(catalog["total"],summary["planning_sources"])
        source_ids=[x["source_id"] for x in catalog["items"]]
        self.assertEqual(len(set(source_ids)),len(source_ids))
        survey_source=next((x for x in catalog["items"] if x["source_id"]=="survey-of-india-maps"),None)
        self.assertIsNotNone(survey_source)
        self.assertEqual(survey_source["verification_status"],"Verified")
        search=get("/api/search",{"q":"WorldCover"})
        self.assertTrue(any(x["source_id"]=="esa-worldcover" for x in search["planning_sources"]))
        detail=get("/api/detail",{"type":"planning_source","id":"esa-worldcover"})
        self.assertIn("CC BY 4.0",detail["reuse"])
        status,result=write("/api/planning-sources/survey-of-india-maps/review","POST",{"verification_status":"Partly verified"})
        self.assertEqual(status,200);self.assertEqual(result["verification_status"],"Partly verified")

    def test_personal_items_sync_across_server_reads_and_backup(self):
        sid="esa-worldcover"
        status,data=write("/api/personal/favourites","POST",{"type":"planning_source","id":sid,"label":"ESA WorldCover","at":"2026-11-10T10:00:00+00:00"})
        self.assertEqual(status,200)
        synced=write("/api/personal/sync","POST",{"bookmarks":[],"collections":[],"activity":[]})[1]
        self.assertTrue(any(x["id"]==sid for x in synced["bookmarks"]))
        status,created=write("/api/personal/collections","POST",{"name":"Studio data","notes":"Local fieldwork","tags":["studio"],"items":[{"type":"planning_source","id":sid,"label":"ESA WorldCover"}]})
        self.assertEqual(status,200)
        self.assertEqual(get("/api/personal")["collections"][0]["items"][0]["id"],sid)
        status,removed=write("/api/personal/favourites","DELETE",{"type":"planning_source","id":sid})
        self.assertEqual(status,200)
        self.assertFalse(any(x["id"]==sid for x in removed["bookmarks"]))
        self.assertTrue(any(x["id"]=="svamitva" for x in removed["bookmarks"]))
        status,snapshot=call("/api/backup.sqlite",raw=True)
        self.assertEqual(status,200);self.assertTrue(snapshot.startswith(b"SQLite format 3"))
        status,export=call("/api/personal/export.json",raw=True)
        self.assertEqual(status,200)
        backup=json.loads(export)
        self.assertEqual(backup["format"],"planning-personal-library")
        self.assertEqual(backup["collections"][0]["name"],"Studio data")
        status,csv_export=call("/api/personal/export.csv",raw=True)
        self.assertEqual(status,200);self.assertTrue(csv_export.startswith(b"\xef\xbb\xbf"))
        self.assertIn(b"collection item",csv_export)
        payload={"format":"planning-personal-library","version":1,
                 "bookmarks":[{"type":"planning_source","id":"esa-worldcover","label":"ESA WorldCover"}],
                 "collections":[{"id":"restore-library","name":"Imported fieldwork","notes":"Flood survey","tags":["fieldwork"],"items":[{"type":"dataset","id":"imported-sample","label":"Imported sample"}]}],
                 "activity":[{"type":"search","id":"","label":"floods","at":"2026-11-10T10:00:00+00:00"}]}
        status,merged=write("/api/personal/import","POST",payload)
        self.assertEqual(status,200);self.assertEqual(merged["imported"]["bookmarks"],1)
        self.assertEqual(merged["imported"]["collection_items"],1)
        self.assertTrue(any(x["name"]=="Studio data" for x in merged["saved"]["collections"]))
        status,repeated=write("/api/personal/import","POST",payload)
        self.assertEqual(status,200);self.assertEqual(repeated["imported"]["bookmarks"],0)
        self.assertEqual(repeated["imported"]["collections"],0)
        self.assertEqual(repeated["imported"]["collection_items"],0)
        status,invalid=write("/api/personal/import","POST",{"format":"other-app","bookmarks":[]})
        self.assertEqual(status,400)

if __name__ == "__main__": unittest.main()
