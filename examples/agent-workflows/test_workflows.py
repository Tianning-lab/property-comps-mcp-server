import json,tempfile,unittest,asyncio
from pathlib import Path
from workflow import run,HERE

class WorkflowTest(unittest.TestCase):
    def test_samples_preserve_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            for name in ('property','economic'):
                result=json.loads(run(name,output=Path(d)).read_text())
                self.assertEqual(result['data'],json.loads((HERE/f'{name}-sample.json').read_text()))
                self.assertEqual(result['mode'],'sample')
    def test_live_requires_explicit_authorization(self):
        with self.assertRaisesRegex(ValueError,'allow-billable'):run('property',live=True)
    def test_mcp_preserves_scope(self):
        try:from evidence_mcp import create_server
        except ImportError:self.skipTest('Install requirements-mcp.txt for MCP tool test')
        async def check():
            with tempfile.TemporaryDirectory() as d:
                path=run('economic',output=Path(d));server=create_server(path)
                names=[t.name for t in await server.list_tools()]
                self.assertEqual(set(names),{'evidence_scope','read_research_evidence'})
        asyncio.run(check())

if __name__=='__main__':unittest.main()
