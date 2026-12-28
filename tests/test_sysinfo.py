import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / 'applications'))
import sysinfo

class T(unittest.TestCase):
    def test_mem(self):
        self.assertEqual(sysinfo.meminfo('MemTotal: 100 kB\nMemAvailable: 40 kB\n'), (102400, 61440))
    def test_cpu(self):
        a = sysinfo.cpu_times('cpu 10 0 10 80 0 0 0 0'); b = sysinfo.cpu_times('cpu 60 0 10 130 0 0 0 0')
        self.assertAlmostEqual(sysinfo.cpu_percent(a, b), 50.0)
    def test_summary(self):
        self.assertIn('MANOS', sysinfo.summary())
unittest.main()
