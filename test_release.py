import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch
from browser_config import choice, launch_spec
from browser_agent import Browser, safe_url, ACTIONS
import memory_agent

class Release(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.b = Browser.__new__(Browser)
        self.b.ensure = AsyncMock()
        self.b.results = [('old','stale')]
        env = patch.dict(os.environ, JARVIS_BROWSER='chrome')
        env.start()
        self.addCleanup(env.stop)

    def test_channels(self):
        for name, engine, channel in [('chrome','chromium','chrome'), ('edge','chromium','msedge'),
                                      ('firefox','firefox',None),('webkit','webkit',None),
                                      ('chromium','chromium',None)]:
            key, opts = launch_spec(name)
            self.assertEqual((key,opts.get('channel')), (engine,channel))
            self.assertEqual('chromium_sandbox' in opts,engine=='chromium')

    def test_brave(self):
        with patch.dict(os.environ,JARVIS_BRAVE_PATH=__file__):
            self.assertEqual(launch_spec('brave')[1]['executable_path'],__file__)

    def test_invalid(self):
        for url in ['javascript:alert(1)','file:///etc/passwd','data:text/html,abc','https://','']:
            with self.assertRaises(ValueError):
                safe_url(url)
        with patch.dict(os.environ,JARVIS_BROWSER='typo'), self.assertRaises(ValueError):
            choice()

    async def test_default(self):
        with patch.dict(os.environ,JARVIS_BROWSER='default'), patch('browser_agent.webbrowser.open',return_value=True) as op:
            for action, text, url in [('open','example.org','https://example.org'),
                    ('search_youtube','A & B','https://www.youtube.com/results?search_query=A+%26+B'),
                    ('search_google','C++','https://www.google.com/search?q=C%2B%2B')]:
                await self.b.act(action,text)
                op.assert_called_with(url,new=2)
            self.assertIn('Unavailable',await self.b.act('read_page',''))
            self.assertEqual(op.call_count,3)
            self.b.ensure.assert_not_awaited()

    async def test_failed_search(self):
        self.b.ensure.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            await self.b.act('search_youtube','test')
        self.assertFalse(self.b.results)

    async def test_fullscreen(self):
        p = self.b.page = AsyncMock()
        p.locator = MagicMock()
        target = p.locator().first
        target.count = AsyncMock(return_value=1)
        target.wait_for = AsyncMock()
        target.hover = AsyncMock()
        target.click = AsyncMock()
        p.evaluate.side_effect = [False,True,True,None,False]
        for action in ['fullscreen','fullscreen','exit_fullscreen','exit_fullscreen']:
            self.assertIn(action,ACTIONS)
            self.assertIn('Verified',await self.b.act(action,''))
        target.click.assert_awaited_once()
        self.assertEqual(p.wait_for_function.await_count,2)

    def test_notes(self):
        with tempfile.TemporaryDirectory() as d, patch.object(memory_agent,'DB',Path(d)/'m.db'):
            memory_agent.memory('remember','Example')
            self.assertIn('Example',memory_agent.context())
            memory_agent.memory('forget','1')
            self.assertEqual(memory_agent.listing(),'')
            self.assertIn('Not saved',memory_agent.memory('remember','password abc'))
