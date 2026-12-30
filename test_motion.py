import unittest
from pathlib import Path
from hardware import Hardware
from setup_motion import choose, ENC, MODELS
from motion import timeline, dimensions
from video import parse_args


class Motion(unittest.TestCase):
    def test_motion_is_independent_of_design(self):
        self.assertFalse(parse_args(["topic"]).motion)
        self.assertTrue(parse_args(["--local","--motion","topic"]).motion)
        self.assertEqual(parse_args(["--motion-model","ltx2b","topic"]).motion_model,"ltx2b")

    def test_tiers(self):
        for ram,gpu,expected in [(15.7,4,"ltx2b"),(16,8,"ltx2b"),(32,12,"ltx13b-fp8"),(64,24,"ltx13b")]:
            hw=Hardware(ram,gpu,100)
            self.assertEqual(choose(hw,set(),100*2**30,True),expected)
            self.assertEqual(choose(hw,{ENC,*MODELS},0),expected)
            self.assertEqual(choose(hw,{ENC,"ltx2b"},0),"ltx2b")
            self.assertTrue(all(d%32==0 for d in dimensions(gpu)))

    def test_no_download_during_render(self):
        hw=Hardware(64,24,100)
        with self.assertRaises(SystemExit):
            choose(hw,set(),100*2**30)
        with self.assertRaises(SystemExit):
            choose(hw,{ENC,"ltx2b"},0,model="ltx13b")
        self.assertEqual(choose(hw,set(),18*2**30,True),"ltx2b")
        with self.assertRaises(SystemExit):
            choose(Hardware(8,2,100),set(),100*2**30,True)

    def test_cut_boundaries(self):
        source=(Path(__file__).parent/"examples/draupadi/scene.js").read_text(encoding="utf8")
        court=timeline(source,[])
        self.assertEqual(len(court),16)
        for shots in (court,timeline("",[{"start":.1,"text":"One"},{"start":19,"text":"Two"}])):
            self.assertEqual([n for a,b,_ in shots for n in range(a,b)],list(range(960)))
