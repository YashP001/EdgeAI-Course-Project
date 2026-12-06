"""Protocol fixtures in memory; not board measurements."""
import struct
import unittest
import zlib
from uart_transport import Board

class Port:
    def __init__(self,data=b'',lines=()): self.data=bytearray(data); self.lines=iter(lines)
    @property
    def timeout(self): return .1
    @timeout.setter
    def timeout(self,value): raise AssertionError('Port settings changed during I/O')
    @property
    def in_waiting(self): return min(len(self.data),3)
    def read(self,n):
        chunk=bytes(self.data[:min(n,3)]); del self.data[:len(chunk)]; return chunk
    def readline(self): return next(self.lines,b'')
    def write(self,payload): self.sent=payload

def down(payload=b'test',seq=0):
    body=b'S'+struct.pack('<IH',seq,len(payload))+payload
    return b'\xb5\x5b'+body+struct.pack('<I',zlib.crc32(body))

def board(port):
    b=Board.__new__(Board); b.s=port; b.command_timeout=5
    b.rx=bytearray(); b.bad_frames=0; b.resyncs=0
    return b

class TransportTests(unittest.TestCase):
    def test_partial_text_reply_without_port_reconfiguration(self):
        b=board(Port(lines=[b'',b'OK ',b'value=1\n']))
        self.assertEqual(b.cmd('GET'),'OK value=1')
    def test_fragmented_binary_frame_preserves_every_byte(self):
        b=board(Port(data=down(b'payload',7)))
        self.assertEqual(b.read_frame(),('S',7,b'payload'))
        self.assertEqual((b.bad_frames,b.resyncs),(0,0))
    def test_corruption_is_counted_instead_of_hidden(self):
        damaged=bytearray(down()); damaged[-1]^=1
        b=board(Port(data=damaged+down(b'good',2)))
        self.assertEqual(b.read_frame(),('S',2,b'good'))
        self.assertGreater(b.bad_frames,0)

if __name__=='__main__': unittest.main()
