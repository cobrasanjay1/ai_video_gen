"""Optional editor skills. Install from upstream without executing their setup scripts."""
from pathlib import Path
import shutil, subprocess, tempfile

sources = [
    ("CloudAI-X/threejs-skills", "9dd1234", "threejs-*"),
    ("bradautomates/claude-video", "03ceb42", "watch"),
    ("JuneYaooo/rea-video", "fc2879f", "rea-video"),
    ("AustinZ21/cinematic-skills", "0e5b3fe", "shot-director"),
    ("anthropics/skills", "719bc4d", "webapp-testing"),
]
dest = Path(__file__).resolve().parent / ".agents" / "skills"
dest.mkdir(exist_ok=True, parents=True)
for repo, revision, pattern in sources:
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder)/"source"
        subprocess.run(["git","clone","--no-checkout","--filter=blob:none",
                        f"https://github.com/{repo}.git",str(path)],check=True)
        subprocess.run(["git","checkout","--detach",revision],cwd=path,check=True)
        skills = [f.parent for f in path.glob("**/"+pattern+"/SKILL.md")]
        if not skills:
            raise RuntimeError("No matching skill in "+repo)
        for skill in skills:
            target=dest/skill.name
            if target.exists():
                print("Keeping",target)
                continue
            if any(f.is_symlink() for f in skill.rglob("*")):
                raise ValueError("Review upstream symlinks before installing "+skill.name)
            shutil.copytree(skill,target)
            print("Installed",target)
