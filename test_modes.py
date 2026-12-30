"""No network, model or GPU required. Run with python -m unittest test_modes."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import cv2
import numpy as np

from hardware import Hardware, candidates, MODELS
import local_design
import local_runtime
import video


class Modes(unittest.TestCase):
    def test_simultaneous_jobs(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(video,"ROOT",Path(tmp)), patch.object(video,"datetime") as clock:
            clock.now.return_value.strftime.return_value = "same-time"
            jobs = {video.new_job() for _ in range(3)}
            self.assertEqual(len(jobs),3)
            self.assertTrue(all(job.is_dir() for job in jobs))

    def test_flags(self):
        self.assertFalse(video.parse_args(["topic"]).local)
        self.assertFalse(video.parse_args(["--codex","topic"]).local)
        self.assertTrue(video.parse_args(["--local","topic"]).local)
        with contextlib.redirect_stderr(io.StringIO()):
            for args in [["--local","--codex"],["--model",local_runtime.MODEL],
                         ["--brief","source.txt"],["--prepare","--plan-only"]]:
                with self.assertRaises(SystemExit):
                    video.parse_args(["topic"]+args)

    def test_default_route_and_no_cloud_fallback(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(video,"ROOT",Path(tmp)), \
             patch.object(video,"analyze"),patch.object(video,"render") as render, \
             patch.object(video,"design") as codex, \
             patch.object(local_design,"design_local",side_effect=RuntimeError("offline")) as local:
            for args in [[],["--codex"]]:
                with patch("sys.argv",["video.py","test"]+args):
                    video.main()
            self.assertEqual(codex.call_count,2)
            self.assertEqual(render.call_count,2)
            with patch("sys.argv",["video.py","test","--local"]):
                with self.assertRaisesRegex(RuntimeError,"offline"):
                    video.main()
            local.assert_called_once()
            self.assertEqual(codex.call_count,2)
            self.assertEqual(render.call_count,2)

    def test_machine_tiers(self):
        for ram,gpu,expected in [
            (8,0,"qwen3:1.7b"), (12,0,"qwen3-vl:2b"), (15.7,4,"qwen2.5vl:3b"),
            (16,6,"qwen3-vl:4b"), (16,8,"qwen3-vl:8b"), (32,12,"qwen3-vl:30b"),
            (32,16,"qwen3-vl:32b"), (32,24,"qwen3-vl:32b"), (64,0,"qwen3-vl:32b"),
            (256,0,"qwen3-vl:235b")]:
            with self.subTest(ram=ram,gpu=gpu):
                hw=Hardware(ram,gpu,300)
                self.assertEqual(candidates(hw,setup=True)[0],expected)
                self.assertEqual(candidates(hw,MODELS)[0],expected)
        self.assertEqual(video.parse_args(["--local","topic"]).model,"auto")

    def test_disk_and_existing_cache(self):
        hw=Hardware(64,24,12)
        self.assertEqual(candidates(hw,setup=True)[0],"qwen3-vl:8b")
        self.assertEqual(candidates(hw,["qwen3-vl:32b"],setup=True),["qwen3-vl:32b",
                         "qwen3-vl:8b","qwen2.5vl:7b","qwen3-vl:4b","qwen2.5vl:3b",
                         "qwen3-vl:2b","qwen3:1.7b"])
        self.assertEqual(candidates(hw,["qwen2.5vl:3b","remote:cloud"]),["qwen2.5vl:3b"])
        with self.assertRaises(SystemExit):
            candidates(hw,[])
        with self.assertRaises(SystemExit):
            candidates(hw,["qwen3:1.7b"],requested="qwen3-vl:8b")

    def test_retry_and_explicit_override(self):
        with patch.object(local_design,"detect",return_value=Hardware(32,24,100)), \
             patch.object(local_design,"server",return_value=contextlib.nullcontext((1,{}))), \
             patch.object(local_design,"installed_models",return_value=["qwen3-vl:8b","qwen3-vl:32b"]), \
             patch.object(local_design,"design_with_model",side_effect=[RuntimeError("oom"),None]) as run:
            local_design.design_local(None,"test","auto")
            self.assertEqual([x.args[2] for x in run.call_args_list],["qwen3-vl:32b","qwen3-vl:8b"])
            run.reset_mock()
            run.side_effect=RuntimeError("oom")
            with self.assertRaises(RuntimeError):
                local_design.design_local(None,"test","qwen3-vl:8b")
            run.assert_called_once()

    def test_no_cloud_models(self):
        with self.assertRaises(ValueError):
            with local_runtime.inference("remote:cloud"):
                self.fail("Nonlocal model accepted")

    def test_narration_filter(self):
        self.assertTrue(local_design.fit("The elders remain silent.",2.2))
        for s in ["Elders / silence.", "Stay quiet. (three words)", "beat3: wait.", "no_think"]:
            self.assertFalse(local_design.fit(s,3))

    def test_court_alignment(self):
        beats={f"beat{i+1}":{"narration":row[2]} for i,row in enumerate(local_design.COURT)}
        self.assertEqual(len(local_design.match_court(beats)),10)
        shifted={"beat1":{"narration":"A game begins."}}
        shifted.update({f"beat{i+2}":beats[f"beat{i+1}"] for i in range(9)})
        matches=local_design.match_court(shifted)
        self.assertIn("Krishna",matches[5])
        self.assertIn("collapses",matches[8])
        self.assertNotIn(9,matches)

    def test_design_contract(self):
        for model,topic in [("qwen3-vl:32b","Draupadi Vastraharan"),(local_runtime.MODEL,"Draupadi Vastraharan"),
                            (local_runtime.TEXT_MODEL,"How a wheel rolls")]:
            with self.subTest(model=model),tempfile.TemporaryDirectory() as tmp:
                job=Path(tmp)
                stats=[dict(median_change=2.1,approximate_cuts=[1.2])]
                local_design.write(job,"analysis.json",stats)
                cv2.imwrite(str(job/"board-1.jpg"),np.full((912,1300,3),105,dtype=np.uint8))
                def ask(prompt,schema,images=None,**kwargs):
                    if images:
                        return dict(palette="ember",motion="flowing",observation="Warm lighting.")
                    return {f"beat{i}":dict(narration="A wheel rolls.",shot="wide",sound="tap",
                                subject="wheel",other="gear",actor="guide",action="meet",stage="city")
                            for i in range(1,11)}
                with patch.object(local_design,"inference",return_value=contextlib.nullcontext(ask)):
                    local_design.design_local(job,topic,model)
                lines=json.loads((job/"lines.json").read_text())
                self.assertEqual(len(lines),10)
                video.captions(job,lines)
                script=(job/"scene.js").read_text(encoding="utf8")
                self.assertIn("function draw(",script)
                self.assertEqual("function drawCourt(" in script,model!=local_runtime.TEXT_MODEL)
                self.assertTrue((job/"video.en.srt").exists())

if __name__=="__main__":
    unittest.main()
