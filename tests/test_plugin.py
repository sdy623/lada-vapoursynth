import unittest
from vapoursynth import core
from src.vslada.plugin import DemosaicPlugin

class TestDemosaicPlugin(unittest.TestCase):
    def setUp(self):
        self.plugin = DemosaicPlugin()

    def test_plugin_initialization(self):
        self.assertIsNotNone(self.plugin)

    def test_demosaic_functionality(self):
        input_clip = core.std.BlankClip(width=640, height=480, color=[0, 0, 0])
        output_clip = self.plugin.process(input_clip)
        self.assertIsNotNone(output_clip)
        self.assertEqual(output_clip.width, 640)
        self.assertEqual(output_clip.height, 480)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            self.plugin.process(None)

if __name__ == '__main__':
    unittest.main()