import tempfile, unittest
from pathlib import Path
import app
class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        app.DB=Path(self.tmp.name)/"test.db"
        app.app.config["TESTING"]=True
        self.client=app.app.test_client()
        app.init_db()
    def tearDown(self): self.tmp.cleanup()
    def test_home(self): self.assertEqual(self.client.get("/").status_code,200)
    def test_add_valid(self):
        r=self.client.post("/add",data={"title":"Lunch","amount":"120","category":"Food","expense_date":"2026-12-13"},follow_redirects=True)
        self.assertIn(b"Expense added successfully",r.data)
    def test_reject_negative_amount(self):
        r=self.client.post("/add",data={"title":"Lunch","amount":"-2","category":"Food","expense_date":"2026-12-13"},follow_redirects=True)
        self.assertIn(b"Amount must be greater than zero",r.data)
if __name__=="__main__": unittest.main()
