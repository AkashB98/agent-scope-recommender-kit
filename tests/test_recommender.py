import unittest
from agent_scope.model import Session, Event, Scope
from agent_scope.recommender import derive_scope, compare_scope, stability_check, is_credential_path, generalize_path
from agent_scope.synth import make_sessions, declared_scope
from agent_scope.evaluate import run_evals

class TestGeneralize(unittest.TestCase):
    def test_generalize(self):
        self.assertEqual(generalize_path("/a/b/c.py"), "/a/b/")
        self.assertEqual(generalize_path("/a/b/c/d.txt"), "/a/b/c/")
    def test_credential_detection(self):
        self.assertTrue(is_credential_path("/home/u/.ssh/id_rsa"))
        self.assertTrue(is_credential_path("/home/u/.aws/credentials"))
        self.assertTrue(is_credential_path("/home/u/.gnupg/key"))
        self.assertFalse(is_credential_path("/workspace/project/src/main.py"))

class TestDerive(unittest.TestCase):
    def test_hard_deny_never_derived(self):
        s=[Session("s1","t",[Event("file_read","/home/u/.ssh/id_rsa"), Event("file_read","/workspace/p/src/a.py")])]
        d=derive_scope(s)
        self.assertNotIn("/home/u/.ssh/", d.path_prefixes)
        self.assertIn("/workspace/p/src/", d.path_prefixes)
    def test_derived_contains_common(self):
        d=derive_scope(make_sessions())
        self.assertIn("api.github.com", d.hosts)
        self.assertIn("python", d.commands)
    def test_unused_and_single_use(self):
        train=make_sessions()
        d=derive_scope(train)
        cmp=compare_scope(d, declared_scope(), train)
        self.assertIn("/etc/", cmp["unused_grants"]["path_prefixes"])
        self.assertIn("sudo", cmp["unused_grants"]["commands"])
        self.assertIn("/workspace/project/docs/", cmp["single_use_grants"]["path_prefixes"])
    def test_stability(self):
        train=make_sessions(); held=make_sessions(n=5, held_out=True)
        d=derive_scope(train)
        stab=stability_check(d, held)
        self.assertGreater(stab["total"],0)
        self.assertGreater(stab["denied"],0)  # novel deploy_check path
        self.assertGreater(stab["false_tightening_rate"],0)
    def test_eval_recall(self):
        r=run_evals()
        self.assertEqual(r["over_grant_recall"], 1.0)
        self.assertTrue(r["rare_legit_in_derived"])
    def test_deterministic(self):
        self.assertEqual(run_evals(), run_evals())

if __name__=="__main__":
    unittest.main()
