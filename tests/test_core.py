import unittest
from src.database import init_db
from src.knowledge_base import docs,retrieve
from src.lead_scoring import score_lead
class TestCore(unittest.TestCase):
    @classmethod
    def setUpClass(cls): init_db()
    def test_documents_load(self): self.assertGreaterEqual(len(docs()),10)
    def test_retrieval(self): self.assertTrue(retrieve("team lead routing",3))
    def test_result_shape(self):
        x=retrieve("basic scheduling",1)[0]
        self.assertIn("title",x); self.assertIn("score",x)
    def test_rule_based_score_is_bounded_and_explainable(self):
        result=score_lead(business_type="Sales team",team_size=20,requirement="CRM integration and pricing")
        self.assertGreaterEqual(result["score"],0)
        self.assertLessEqual(result["score"],100)
        self.assertTrue(result["reasons"])
if __name__=="__main__": unittest.main()
