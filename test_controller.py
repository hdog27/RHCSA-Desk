import unittest
from unittest.mock import patch
import controller

class Safety(unittest.TestCase):
    def test_pair(self):
        calls = []
        def fake(op, vm, *args):
            calls.append(op)
            if op == 'config':
                return 'name: desk-'+('a' if vm=='900' else 'b')+'\ntags: desk-disposable'
            if op == 'status': return 'status: stopped'
            if op == 'listsnapshot': return '-> deskbase'
            return ''
        with patch.object(controller,'qm',side_effect=fake):
            controller.pair(['900','901'],'restore deskbase')
            self.assertEqual(calls[-2:],['rollback','rollback'])
            controller.pair(['900','901'],'capture deskexamq0')
            self.assertEqual(calls[-2:],['snapshot','snapshot'])
            calls.clear()
            for ids, body in [(['900','900'],'restore deskbase'),(['901','900'],'restore deskbase'),
                              (['900','901'],'restore deskbase;exit'),(['900','901'],'restore deskexamq2')]:
                with self.assertRaises(ValueError):
                    controller.pair(ids,body)
            self.assertNotIn('rollback',calls)
        with patch.object(controller,'qm',side_effect=lambda op,*args:'status: running' if op=='status' else fake(op,*args)):
            with self.assertRaises(ValueError):
                controller.pair(['900','901'],'restore deskbase')
            self.assertNotIn('rollback',calls)

class Grading(unittest.TestCase):
    def test_storage(self):
        with patch.object(controller.subprocess,'run') as run:
            run.return_value.stdout=b'LVM1-1111?00011110000\n'
            self.assertEqual(controller.storage()[0],200)
            self.assertEqual(run.call_args.args[0][-3:],['desk-b','python3','-'])
            run.return_value.stdout=b'other text'
            self.assertEqual(controller.storage()[0],503)
