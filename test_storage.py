import unittest
from storage import grade, M, TYPE

class Storage(unittest.TestCase):
    def test_grow(self):
        data=dict(type='lvm',name='deskvg-data',size=768*M,uuid='abc',fstype='xfs')
        data['maj:min']='253:3'
        part=dict(type='part',size=2048*M,parttype=TYPE,fstype='LVM2_member',children=[data])
        disk=dict(type='disk',size=4096*M,pttype='gpt',children=[part])
        def run(entry):
            return grade([disk],{('253:3','/mnt/deskdata','xfs')},set(),entry,735*M)
        self.assertEqual(run('UUID=abc /mnt/deskdata xfs defaults 0 0'),[True]*6+[False]+[True]*5+[False]*4)
        self.assertFalse(run('UUID=abc /mnt/deskdata xfs noauto 0 0')[11])
        self.assertFalse(run('UUID=bad /mnt/deskdata xfs defaults 0 0')[11])
        part['children']=[]
        self.assertIsNone(run('')[4])
        part['vg']=True
        self.assertTrue(run('')[4])
        with self.assertRaises(ValueError):
            grade([disk,disk],set(),set(),'',0)
