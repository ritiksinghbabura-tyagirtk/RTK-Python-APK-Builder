from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ProjectStructureTests(unittest.TestCase):
    def test_required_scripts_exist(self):
        for name in (
            "setup.sh",
            "doctor.sh",
            "verify.sh",
            "build_apk.sh",
            "installer/android-env.sh",
            "scripts/materialize_buildozer_spec.py",
            "scripts/setup_portable_overlay.py",
            "scripts/permanent_hostpython_fix.py",
        ):
            with self.subTest(name=name):
                self.assertTrue((ROOT / name).is_file(), name)

    def test_spec_template_has_runtime_tokens(self):
        spec = ROOT / "templates/hello_kivy/buildozer.spec.in"
        content = spec.read_text()
        for token in ("@RTK_OVERLAY@", "@RTK_NDK@", "@RTK_ANT@"):
            with self.subTest(token=token):
                self.assertEqual(content.count(token), 1)

    def test_template_does_not_contain_this_machine_paths(self):
        content = (ROOT / "templates/hello_kivy/buildozer.spec.in").read_text()
        self.assertNotIn("/root/RTK_PYTHON_APK_BUILDER", content)
        self.assertNotIn("/root/RTK_ANDROID_TOOLCHAIN", content)

    def test_android_app_entrypoint_exists(self):
        self.assertTrue((ROOT / "templates/hello_kivy/main.py").is_file())

    def test_build_script_does_not_clean_cache(self):
        content = (ROOT / "build_apk.sh").read_text()
        self.assertNotIn("android clean", content)
        self.assertNotIn("rm -rf .buildozer", content)


if __name__ == "__main__":
    unittest.main()
