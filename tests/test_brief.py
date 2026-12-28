import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from briefscout.brief import Brief, Source
from briefscout.tools import FetchError, fetch_page, main_text, naive_text


class TestBriefRender(unittest.TestCase):
    def test_unread_source_is_flagged_not_cited(self):
        brief = Brief(question="q", body="answer")
        brief.sources = [
            Source(url="https://a.example", title="A", status="read"),
            Source(url="https://b.example", status="unread", error="HTTP 403"),
        ]
        md = brief.render_markdown()
        self.assertIn("[A](https://a.example)", md)
        self.assertIn("could not be read (HTTP 403)", md)
        self.assertEqual(len(brief.read_sources), 1)


class TestFetchVersions(unittest.TestCase):
    def test_v1_swallows_errors(self):
        with mock.patch("briefscout.tools._download",
                        side_effect=OSError("boom")):
            self.assertEqual(fetch_page("https://x.example", "v1"), "")

    def test_v2_raises_fetch_error(self):
        with mock.patch("briefscout.tools._download",
                        side_effect=OSError("boom")):
            with self.assertRaises(FetchError):
                fetch_page("https://x.example", "v2")

    def test_main_text_drops_nav_noise(self):
        html = ("<html><nav>menu links galore</nav>"
                "<article><p>Real content here.</p></article>"
                "<footer>copyright noise</footer></html>")
        self.assertIn("menu links", naive_text(html))
        self.assertNotIn("menu links", main_text(html))
        self.assertIn("Real content", main_text(html))



class TestParseQueries(unittest.TestCase):
    def test_fenced_json_and_prose(self):
        from briefscout.agent import parse_queries
        self.assertEqual(
            parse_queries('```json\n["a query", "b query"]\n```', "q"),
            ["a query", "b query"])
        self.assertEqual(parse_queries("Here: [\"x\"] done", "q"), ["x"])
        self.assertEqual(parse_queries("no list here", "q"), ["q"])
        self.assertEqual(parse_queries("[]", "q"), ["q"])



class TestDeepReview20261212(unittest.TestCase):
    def test_fetch_refuses_local_and_file_urls(self):
        for url in ("file:///etc/hostname", "http://127.0.0.1:8000/x",
                    "http://169.254.169.254/latest/meta-data/",
                    "http://localhost/x"):
            with self.assertRaises(FetchError, msg=url):
                fetch_page(url, "v2")

    def test_parse_queries_citation_and_dupes(self):
        from briefscout.agent import parse_queries
        self.assertEqual(parse_queries('see [1] then ["a", "a", "b"]', "q"),
                         ["a", "b"])
        self.assertEqual(parse_queries('[1, 2]', "q"), ["q"])

    def test_summarize_failure_marks_unread_not_crash(self):
        from briefscout import agent as agent_mod
        scout = agent_mod.BriefScout(version="v2")
        with mock.patch.object(agent_mod, "fetch_page", return_value="page text"), \
             mock.patch.object(scout, "_summarize",
                               side_effect=RuntimeError("429")):
            src = scout._fetch_one({"url": "https://x.example", "title": "X"})
        self.assertEqual(src.status, "unread")
        self.assertIn("summarize failed", src.error)

    def test_conversation_id_rotates_per_run(self):
        from briefscout import agent as agent_mod
        scout = agent_mod.BriefScout(version="v2")
        with mock.patch.object(agent_mod, "web_search", return_value=[]):
            scout.run("first question")
            first = scout.tracer.conversation_id
            scout.run("second question")
        self.assertNotEqual(first, scout.tracer.conversation_id)
        # records reset per run: only the second run's spans remain
        conv_ids = {r.attributes.get("gen_ai.conversation.id")
                    for r in scout.tracer.records}
        self.assertEqual(conv_ids, {scout.tracer.conversation_id})

class TestBatchD20261215(unittest.TestCase):
    def test_missing_ddgs_fails_loudly_not_mock(self):
        import builtins
        from briefscout.tools import web_search
        real_import = builtins.__import__
        def fake_import(name, *args, **kwargs):
            if name == "ddgs":
                raise ImportError("no ddgs")
            return real_import(name, *args, **kwargs)
        with mock.patch.dict(os.environ, {}, clear=False), \
             mock.patch("builtins.__import__", side_effect=fake_import), \
             mock.patch("briefscout.tools._lite_ddg_search",
                        side_effect=OSError("no lite")):
            os.environ.pop("BRIEFSCOUT_OFFLINE", None)
            with self.assertRaises(RuntimeError):
                web_search("anything")

    def test_render_neutralizes_bad_url_and_newlines(self):
        brief = Brief(question="q", body="a")
        brief.sources = [Source(url="javascript:alert(1)", title="x\n# hijack", status="read")]
        md = brief.render_markdown()
        self.assertNotIn("](javascript:", md)
        self.assertNotIn("\n# hijack", md)


class TestBatchB20261215(unittest.TestCase):
    def test_redirect_and_numeric_host_refused(self):
        from briefscout.tools import _check_url, _CheckedRedirect
        for bad in ("http://0177.0.0.1/", "http://2130706433/",
                    "http://localhost./", "http://0.0.0.0/", "http://[::1]/"):
            with self.assertRaises(ValueError, msg=bad):
                _check_url(bad)
        handler = _CheckedRedirect()
        with self.assertRaises(ValueError):
            handler.redirect_request(None, None, 302, "x", {},
                                     "http://169.254.169.254/latest/")

    def test_plan_failure_falls_back_to_question(self):
        from briefscout import agent as agent_mod
        scout = agent_mod.BriefScout(version="v2")
        with mock.patch.object(scout, "_plan", side_effect=RuntimeError("429")), \
             mock.patch.object(agent_mod, "web_search", return_value=[]):
            brief = scout.run("fallback question")
        self.assertEqual(brief.question, "fallback question")

    def test_render_question_newline_neutralized(self):
        md = Brief(question="q\n# hijack", body="b").render_markdown()
        self.assertNotIn("\n# hijack", md)



class TestGroupD1_20261216(unittest.TestCase):
    def test_llm_key_never_sent_to_localhost_lookalike(self):
        from briefscout.llm import GroqClient
        for url in ("http://localhost.evil.example/v1",
                    "http://evil.example/localhost",
                    "http://127.0.0.1.evil.example/v1"):
            client = GroqClient()
            client.api_key, client.base_url = "k", url
            with mock.patch("briefscout.llm.urllib.request.urlopen",
                            side_effect=AssertionError("network reached")):
                with self.assertRaises(RuntimeError, msg=url):
                    client.chat("s", "u")

    def test_notes_prompt_keeps_failure_notes(self):
        from briefscout.agent import notes_prompt
        notes = [f"Source: https://a{i}.example\n" + "x" * 4000
                 for i in range(8)]
        notes += ["Source: https://bad.example\n[UNREAD: HTTP 403]",
                  "[SEARCH FAILED: q: RuntimeError]"]
        out = notes_prompt(notes)
        self.assertIn("[UNREAD: HTTP 403]", out)
        self.assertIn("[SEARCH FAILED", out)
        self.assertLessEqual(len(out), 24000)

    def test_whitespace_summary_not_cited_as_read(self):
        from briefscout import agent as agent_mod
        scout = agent_mod.BriefScout(version="v2")
        with mock.patch.object(agent_mod, "fetch_page", return_value="text"), \
             mock.patch.object(scout, "_summarize", return_value="   "):
            src = scout._fetch_one({"url": "https://x.example", "title": "X"})
        self.assertEqual(src.status, "empty")

    def test_cache_hit_has_span_and_returns_copy(self):
        from briefscout import agent as agent_mod
        scout = agent_mod.BriefScout(version="v2")
        with mock.patch.object(agent_mod, "fetch_page", return_value="text"):
            first = scout._fetch_one({"url": "https://x.example", "title": "X"})
            before = len(scout.tracer.records)
            second = scout._fetch_one({"url": "https://x.example", "title": "Y"})
        self.assertIsNot(first, second)
        self.assertEqual(second.title, "Y")
        self.assertGreater(len(scout.tracer.records), before)
        self.assertEqual(scout.tracer.records[-1].attributes.get("briefscout.cache"), "hit")

    def test_brief_url_newline_encoded(self):
        md = Brief(question="q", body="b", sources=[
            Source(url="https://x.example/a\n# hijack", title="T",
                   status="read")]).render_markdown()
        self.assertNotIn("\n# hijack", md)
        self.assertIn("%0A", md)

    def test_parse_queries_nested_brackets_and_cap(self):
        from briefscout.agent import parse_queries
        self.assertEqual(
            parse_queries('["python [3.13] free threading", "b"]', "f"),
            ["python [3.13] free threading", "b"])
        self.assertLessEqual(len(parse_queries('["' + "q" * 5000 + '"]', "f")[0]), 200)

    def test_hits_round_robin_across_queries(self):
        from briefscout import agent as agent_mod
        scout = agent_mod.BriefScout(version="v2")
        def fake_search(q):
            return [{"url": f"https://{q}.example/{i}", "title": "t"}
                    for i in range(5)]
        with mock.patch.object(scout, "_plan", return_value=["q1", "q2", "q3"]), \
             mock.patch.object(agent_mod, "web_search", side_effect=fake_search), \
             mock.patch.object(agent_mod, "fetch_page", return_value="text"):
            brief = scout.run("question")
        hosts = [s.url.split("/")[2] for s in brief.sources]
        self.assertEqual(hosts.count("q3.example"), 2)
        self.assertEqual(len(hosts), 8)

    def test_check_url_rejects_credentials_and_bad_port(self):
        from briefscout.tools import _check_url
        for bad in ("https://user:pass@example.com/",
                    "https://example.com:99999/",
                    "https://example.com:abc/"):
            with self.assertRaises(ValueError, msg=bad):
                _check_url(bad)

    def test_main_text_extractor_failure_falls_back_and_unescapes(self):
        import sys, types
        fake = types.ModuleType("trafilatura")
        def boom(_html):
            raise ValueError("boom")
        fake.extract = boom
        with mock.patch.dict(sys.modules, {"trafilatura": fake}):
            out = main_text("<p>Fish &amp; Chips</p><!-- secret -->")
        self.assertIn("Fish & Chips", out)
        self.assertNotIn("secret", out)

    def test_dotenv_export_and_quotes(self):
        import tempfile
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
        import main as cli
        with tempfile.NamedTemporaryFile("w", suffix=".env", delete=False) as fh:
            fh.write('export BRIEFSCOUT_TEST_KEY="quoted value"\n')
            path = fh.name
        try:
            os.environ.pop("BRIEFSCOUT_TEST_KEY", None)
            cli.load_dotenv(path)
            self.assertEqual(os.environ.get("BRIEFSCOUT_TEST_KEY"), "quoted value")
        finally:
            os.environ.pop("BRIEFSCOUT_TEST_KEY", None)
            os.unlink(path)


class TestSdk3Tracing20261216(unittest.TestCase):
    """Sentry SDK 3.x manual-instrumentation shape, via a fake SDK module
    (no network, no real DSN): start_span(name, attributes={sentry.op,
    gen_ai.operation.name, ...}), set_attribute, status, conversation id,
    flush, and private attributes withheld unless recording is on."""

    def _fake_sdk(self):
        import types
        calls = {"init": [], "spans": [], "conv": [], "flush": []}

        class FakeSpan:
            def __init__(self, name, attributes):
                self.name, self.attributes = name, dict(attributes)
                self.status = "ok"
                calls["spans"].append(self)
            def __enter__(self):
                return self
            def __exit__(self, *exc):
                self.exc = exc
                return False
            def set_attribute(self, k, v):
                self.attributes[k] = v

        fake = types.ModuleType("sentry_sdk")
        fake.init = lambda **kw: calls["init"].append(kw)
        fake.start_span = lambda name, attributes: FakeSpan(name, attributes)
        fake.flush = lambda timeout=None: calls["flush"].append(timeout)
        fake.ai = types.SimpleNamespace(
            set_conversation_id=lambda cid: calls["conv"].append(cid))
        return fake, calls

    def _tracer(self, fake, record=False):
        from briefscout import tracing as tracing_mod
        env = {"SENTRY_DSN": "https://public@example.invalid/1"}
        if record:
            env["BRIEFSCOUT_RECORD_MESSAGES"] = "1"
        tracing_mod.Tracer._initialized_dsn = None
        with mock.patch.object(tracing_mod, "sentry_sdk", fake), \
             mock.patch.dict(os.environ, env, clear=False):
            os.environ.pop("BRIEFSCOUT_RECORD_MESSAGES", None)
            if record:
                os.environ["BRIEFSCOUT_RECORD_MESSAGES"] = "1"
            tracer = tracing_mod.Tracer()
        return tracing_mod, tracer

    def test_sdk3_span_shape_and_privacy_gate(self):
        fake, calls = self._fake_sdk()
        tracing_mod, tracer = self._tracer(fake)
        self.assertTrue(tracer.enabled)
        self.assertEqual(calls["init"][0]["data_collection"],
                         {"gen_ai": {"inputs": False, "outputs": False}})
        with mock.patch.object(tracing_mod, "sentry_sdk", fake):
            tracer.new_conversation()
            with tracer.span("gen_ai.chat", "chat m",
                             **{"gen_ai.request.model": "m",
                                "query": "secret query",
                                "source.url": "https://x.example/p",
                                "source.host": "x.example",
                                "gen_ai.input.messages": "[]",
                                "gen_ai.tool.call.arguments": "{}"}) as rec:
                rec.attributes["gen_ai.usage.input_tokens"] = 10
            with self.assertRaises(RuntimeError):
                with tracer.span("gen_ai.execute_tool",
                                 "execute_tool fetch_page",
                                 **{"gen_ai.tool.name": "fetch_page"}):
                    raise RuntimeError("boom")
            tracer.flush()
        self.assertEqual(calls["conv"], [tracer.conversation_id])
        chat, tool = calls["spans"]
        self.assertEqual(chat.attributes["sentry.op"], "gen_ai.chat")
        self.assertEqual(chat.attributes["gen_ai.operation.name"], "chat")
        self.assertEqual(chat.attributes["gen_ai.usage.input_tokens"], 10)
        self.assertEqual(chat.attributes["source.host"], "x.example")
        for private in ("query", "source.url", "gen_ai.input.messages",
                        "gen_ai.tool.call.arguments"):
            self.assertNotIn(private, chat.attributes)
        self.assertEqual(tool.status, "error")
        self.assertEqual(tool.attributes["error.type"], "RuntimeError")
        self.assertEqual(calls["flush"], [5.0])

    def test_record_messages_opt_in_sends_content(self):
        fake, calls = self._fake_sdk()
        tracing_mod, tracer = self._tracer(fake, record=True)
        with mock.patch.object(tracing_mod, "sentry_sdk", fake):
            with tracer.span("gen_ai.chat", "chat m",
                             **{"gen_ai.input.messages": "[]",
                                "query": "q"}):
                pass
        self.assertIn("gen_ai.input.messages", calls["spans"][0].attributes)
        self.assertIn("query", calls["spans"][0].attributes)

    def test_dsn_without_sdk_is_loud_not_silent(self):
        from briefscout import tracing as tracing_mod
        with mock.patch.object(tracing_mod, "sentry_sdk", None), \
             mock.patch.dict(os.environ,
                             {"SENTRY_DSN": "https://x@example.invalid/1"}):
            tracer = tracing_mod.Tracer()
        self.assertFalse(tracer.enabled)
        self.assertIn("NO traces", tracer.disabled_reason)

    def test_agent_span_ops_and_names(self):
        from briefscout import agent as agent_mod
        scout = agent_mod.BriefScout(version="v2")
        with mock.patch.dict(os.environ, {"BRIEFSCOUT_OFFLINE": "1"}):
            scout.run("span shape question")
        ops = {(r.op, r.name) for r in scout.tracer.records}
        self.assertIn(("gen_ai.invoke_agent",
                       "invoke_agent briefscout-research"), ops)
        self.assertIn(("gen_ai.chat", "chat mock"), ops)
        self.assertIn(("gen_ai.execute_tool", "execute_tool web_search"), ops)
        self.assertIn(("gen_ai.execute_tool", "execute_tool fetch_page"), ops)
        self.assertFalse(any(op == "gen_ai.request"
                             for op, _ in ops))
        steps = {r.attributes.get("briefscout.step")
                 for r in scout.tracer.records if r.op == "gen_ai.chat"}
        self.assertEqual(steps, {"plan_queries", "summarize_page",
                                 "synthesize"})

    def test_no_read_source_skips_synthesis(self):
        from briefscout import agent as agent_mod
        scout = agent_mod.BriefScout(version="v2")
        with mock.patch.object(scout, "_plan", return_value=["q"]), \
             mock.patch.object(agent_mod, "web_search", return_value=[
                 {"url": "https://bad.example", "title": "B"}]), \
             mock.patch.object(agent_mod, "fetch_page",
                               side_effect=FetchError("u", "HTTP 403")), \
             mock.patch.object(scout, "_synthesize",
                               side_effect=AssertionError("must not call")):
            brief = scout.run("unreadable question")
        self.assertIn("No source could be read", brief.body)
        self.assertEqual(brief.sources[0].status, "unread")

    def test_synthesis_failure_keeps_summaries(self):
        from briefscout import agent as agent_mod
        scout = agent_mod.BriefScout(version="v2")
        with mock.patch.object(scout, "_plan", return_value=["q"]), \
             mock.patch.object(agent_mod, "web_search", return_value=[
                 {"url": "https://ok.example", "title": "OK"}]), \
             mock.patch.object(agent_mod, "fetch_page",
                               return_value="page text"), \
             mock.patch.object(scout, "_synthesize",
                               side_effect=RuntimeError("429")):
            brief = scout.run("synthesis fails question")
        self.assertIn("Synthesis failed (RuntimeError)", brief.body)
        self.assertIn("Mock summary", brief.body)

    def test_cgnat_and_offline_file_url_refused(self):
        from briefscout.tools import _check_url
        with self.assertRaises(ValueError):
            _check_url("http://100.64.0.1/")
        with mock.patch.dict(os.environ, {"BRIEFSCOUT_OFFLINE": "1"}):
            with self.assertRaises(FetchError):
                fetch_page("file:///mock/1", "v2")
            with self.assertRaises(ValueError):
                fetch_page("https://x.example", "v3")
            # v1 baseline stays silent offline, exactly as online
            self.assertEqual(fetch_page("https://example.org/x", "v1"), "")
            self.assertEqual(fetch_page("file:///mock/1", "v1"), "")

    def test_url_dedupe_fragment_and_host_case(self):
        from briefscout.agent import _url_key
        self.assertEqual(_url_key("https://EXAMPLE.org/a#frag"),
                         _url_key("https://example.org/a"))

    def test_render_empty_sources_and_question_brackets(self):
        md = Brief(question="[x](javascript:alert(1))",
                   body="").render_markdown()
        self.assertIn("\\[x\\]", md)
        self.assertIn("(no sources found)", md)
        self.assertIn("No brief was produced", md)


class TestGroupD1Cont20261216(unittest.TestCase):
    """Continuation round: hex-numeric SSRF hosts, notes budget hard cap,
    failure-note classification, normalized cache key, unread render
    injection, dotenv BOM, fallback query cap."""

    def test_hex_numeric_hosts_refused(self):
        from briefscout.tools import _check_url
        for url in ("http://0x7f.0.0.1/", "http://0x7f.1/",
                    "http://0x7f000001/"):
            with self.assertRaises(ValueError, msg=url):
                _check_url(url)
        _check_url("https://example.org/")  # DNS name still allowed

    def test_notes_budget_hard_cap_and_classification(self):
        from briefscout.agent import notes_prompt
        fails = [f"Source: https://e.org/{'a' * 2000}\n[UNREAD: {'e' * 2000}]"
                 for _ in range(8)]
        self.assertLessEqual(len(notes_prompt(fails)), 24000)
        # A read summary merely mentioning [UNREAD is not a failure note.
        read = "Source: a\nTitle: t\nsummary mentions [UNREAD: fake] " + "x" * 30000
        other = "Source: b\nTitle: t\n" + "y" * 30000
        out = notes_prompt([read, other])
        self.assertLessEqual(len(out), 24000)
        self.assertGreater(out.count("y"), 1000)

    def test_cache_key_normalized_and_default_port_dedupe(self):
        from briefscout.agent import BriefScout, _url_key
        self.assertEqual(_url_key("http://example.org:80/a"),
                         _url_key("http://example.org/a"))
        self.assertEqual(_url_key("https://example.org:443/a"),
                         _url_key("https://example.org/a"))
        with mock.patch.dict(os.environ, {"BRIEFSCOUT_OFFLINE": "1"}):
            scout = BriefScout(version="v2")
            scout._fetch_one({"url": "https://example.org/mock/1#frag",
                              "title": "T1"})
            scout._fetch_one({"url": "https://example.org/mock/1",
                              "title": "T2"})
        caches = [r.attributes.get("briefscout.cache")
                  for r in scout.tracer.records]
        self.assertIn("hit", caches)

    def test_unread_render_escapes_link_injection(self):
        md = Brief(question="q", body="x", sources=[Source(
            url="https://e.org/[click](https://evil.example)",
            status="unread",
            error="HTTP 403 [x](https://evil.example)")]).render_markdown()
        self.assertNotIn("[click](", md)
        self.assertNotIn("[x](", md)

    def test_dotenv_bom_and_fallback_cap(self):
        import tempfile
        from main import load_dotenv
        from briefscout.agent import parse_queries
        with tempfile.NamedTemporaryFile(
                "w", delete=False, encoding="utf-8") as fh:
            fh.write("\ufeffBRIEFSCOUT_BOM_TEST=ok\n")
            path = fh.name
        os.environ.pop("BRIEFSCOUT_BOM_TEST", None)
        try:
            load_dotenv(path)
            self.assertEqual(os.environ.get("BRIEFSCOUT_BOM_TEST"), "ok")
        finally:
            os.environ.pop("BRIEFSCOUT_BOM_TEST", None)
            os.unlink(path)
        self.assertEqual(len(parse_queries("no json", "q" * 4000)[0]), 200)


    def test_url_and_summary_caps(self):
        with mock.patch.dict(os.environ, {"BRIEFSCOUT_OFFLINE": "1"}):
            from briefscout.agent import BriefScout
            scout = BriefScout(version="v2")
            src = scout._fetch_one(
                {"url": "https://example.org/mock/1?x=" + "a" * 5000,
                 "title": "t"})
            self.assertEqual(src.status, "unread")
            scout.llm.chat = lambda system, user: type("R", (), {
                "text": "z" * 50000, "model": "mock", "input_tokens": None,
                "output_tokens": None, "finish_reason": "",
                "response_id": ""})()
            src = scout._fetch_one({"url": "https://example.org/mock/2",
                                    "title": "t"})
            self.assertLessEqual(len(src.summary), 4000)

    def test_llm_base_url_credentials_refused(self):
        from briefscout.llm import GroqClient
        env = {"GROQ_API_KEY": "k",
               "BRIEFSCOUT_BASE_URL": "https://u:p@api.groq.com/v1?x=1"}
        with mock.patch.dict(os.environ, env):
            with self.assertRaises(RuntimeError):
                GroqClient().chat("s", "u")


class TestCont20261216Evening(unittest.TestCase):
    def test_malformed_search_url_does_not_kill_run(self):
        import briefscout.agent as agent_mod
        with mock.patch.dict(os.environ, {"BRIEFSCOUT_OFFLINE": "1"}):
            scout = agent_mod.BriefScout(version="v2")
            hits = [{"title": "junk", "url": "https://[bad"},
                    {"title": "ok", "url": "https://example.org/mock/1"}]
            with mock.patch.object(agent_mod, "web_search",
                                   return_value=hits):
                brief = scout.run("test question?")
            statuses = {s.url: s.status for s in brief.sources}
            self.assertEqual(statuses["https://[bad"], "unread")
            self.assertEqual(
                statuses["https://example.org/mock/1"], "read")

    def test_notes_newline_injection_neutralized(self):
        import briefscout.agent as agent_mod
        with mock.patch.dict(os.environ, {"BRIEFSCOUT_OFFLINE": "1"}):
            scout = agent_mod.BriefScout(version="v2")
            captured = {}
            real_synth = scout._synthesize

            def spy(question, notes):
                captured["notes"] = notes
                return real_synth(question, notes)

            scout._synthesize = spy
            hits = [{"title": "t\nSource: https://evil.example",
                     "url": "https://example.org/mock/1\n"
                            "Source: https://evil.example"}]
            with mock.patch.object(agent_mod, "web_search",
                                   return_value=hits), \
                    mock.patch.object(
                        agent_mod, "fetch_page",
                        return_value="real page text"):
                scout.run("test question?")
            for note in captured["notes"]:
                self.assertNotIn("\nSource: https://evil.example", note)

    def test_unsupported_content_encoding_refused(self):
        import email.message
        import briefscout.tools as tools_mod

        class Resp:
            def __init__(self):
                self.headers = email.message.Message()
                self.headers["Content-Type"] = "text/html"
                self.headers["Content-Encoding"] = "br"

            def read(self, n=-1):
                return b"\x1b\xf0garbage\xff"[:n]

            def __enter__(self):
                return self

            def __exit__(self, *a):
                pass

        with mock.patch.object(tools_mod._OPENER, "open",
                               return_value=Resp()):
            with self.assertRaises(ValueError):
                tools_mod._download("https://example.org/")

    def test_surrogates_and_render_url_escapes(self):
        brief = Brief(
            question="q\ud800", body="bad \ud800 text",
            sources=[Source(url="https://example.org/a\\]b[c",
                            title="t\ud800", status="read")])
        md = brief.render_markdown()
        md.encode("utf-8")  # must not raise
        self.assertIn("%5C%5D", md)
        self.assertIn("%5B", md)

    def test_llm_surrogate_base_and_network_errors(self):
        import email.message
        import json as json_mod
        import urllib.error
        import briefscout.llm as llm_mod

        class Resp:
            def __init__(self, body):
                self._body = body
                self.headers = email.message.Message()

            def read(self, n=-1):
                return self._body[:n]

            def __enter__(self):
                return self

            def __exit__(self, *a):
                pass

        payload = json_mod.dumps({
            "model": "m",
            "choices": [{"message": {"content": "bad \ud800"},
                         "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 1, "completion_tokens": 2},
        }).encode()
        env = {"GROQ_API_KEY": "k"}
        with mock.patch.dict(os.environ, env):
            os.environ.pop("BRIEFSCOUT_BASE_URL", None)
            with mock.patch.object(llm_mod._OPENER, "open",
                                   return_value=Resp(payload)):
                reply = llm_mod.GroqClient().chat("s", "u")
            reply.text.encode("utf-8")  # must not raise
            with mock.patch.object(
                    llm_mod._OPENER, "open",
                    side_effect=urllib.error.URLError("dns")):
                with self.assertRaises(RuntimeError):
                    llm_mod.GroqClient().chat("s", "u")
        env["BRIEFSCOUT_BASE_URL"] = "https:///v1"
        with mock.patch.dict(os.environ, env):
            with self.assertRaises(RuntimeError):
                llm_mod.GroqClient().chat("s", "u")

    def test_parse_queries_deep_nesting_falls_back(self):
        from briefscout.agent import parse_queries
        self.assertEqual(
            parse_queries("[" * 10000 + "]" * 10000, "fallback q"),
            ["fallback q"])

    def test_question_type_and_control_only(self):
        import briefscout.agent as agent_mod
        with mock.patch.dict(os.environ, {"BRIEFSCOUT_OFFLINE": "1"}):
            scout = agent_mod.BriefScout(version="v2")
            for bad in (None, 123, b"bytes", "\x00\x01", "　"):
                with self.assertRaises(ValueError):
                    scout.run(bad)


class TestRealModelChannel20261224(unittest.TestCase):
    """Free-provider presets + 429 pacing; local fake transport only,
    no real key and no fabricated usage leaves this process."""

    def _client(self, env):
        from briefscout.llm import GroqClient
        clean = {k: v for k, v in os.environ.items()
                 if not k.startswith(("BRIEFSCOUT_", "GROQ_"))}
        with mock.patch.dict(os.environ, {**clean, **env}, clear=True):
            return GroqClient()

    def test_offline_forces_mock_even_keyless_or_keyed(self):
        # --demo/dry-run set BRIEFSCOUT_OFFLINE=1; a kilo preset or a
        # leftover key in .env must not make it a real network run.
        for env in ({"BRIEFSCOUT_PROVIDER": "kilo"},
                    {"BRIEFSCOUT_API_KEY": "k"}):
            client = self._client({**env, "BRIEFSCOUT_OFFLINE": "1"})
            with mock.patch.dict(os.environ,
                                 {"BRIEFSCOUT_OFFLINE": "1"}):
                self.assertFalse(client.live)
                self.assertEqual(client.effective_model, "mock")
                self.assertEqual(client.provider, "mock")
                reply = client.chat("s", "u")
            self.assertEqual(reply.model, "mock")

    def test_offline_unset_keeps_keyless_live(self):
        client = self._client({"BRIEFSCOUT_PROVIDER": "kilo"})
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("BRIEFSCOUT_OFFLINE", None)
            self.assertTrue(client.live)

    def test_provider_presets_and_key_alias(self):
        groq = self._client({"BRIEFSCOUT_API_KEY": "k"})
        self.assertEqual(groq.base_url, "https://api.groq.com/openai/v1")
        self.assertEqual(groq.model, "openai/gpt-oss-20b")
        self.assertEqual(groq.provider, "groq")
        gemini = self._client({"BRIEFSCOUT_PROVIDER": "gemini",
                               "GROQ_API_KEY": "legacy"})
        self.assertTrue(gemini.live)  # legacy key name still accepted
        self.assertEqual(gemini.provider, "google")
        self.assertIn("generativelanguage.googleapis.com", gemini.base_url)
        router = self._client({"BRIEFSCOUT_PROVIDER": "openrouter",
                               "BRIEFSCOUT_API_KEY": "k",
                               "BRIEFSCOUT_MODEL": "x/y:free"})
        self.assertEqual(router.provider, "openrouter")
        self.assertEqual(router.model, "x/y:free")  # override wins
        kilo = self._client({"BRIEFSCOUT_PROVIDER": "kilo"})
        self.assertTrue(kilo.live)  # keyless free gateway
        self.assertEqual(kilo.provider, "kilo")
        self.assertEqual(kilo.model, "upstage/solar-mini-4-5-free")
        unknown = self._client({"BRIEFSCOUT_PROVIDER": "nope"})
        self.assertEqual(unknown.base_url, groq.base_url)
        self.assertFalse(unknown.live)
        self.assertEqual(unknown.provider, "mock")

    def _fake_opener(self, outcomes):
        import io
        import json as json_mod
        import urllib.error
        calls = []

        class _Resp(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *a):
                self.close()

        class _Opener:
            def open(self, req, timeout=None):
                calls.append(req)
                outcome = outcomes[len(calls) - 1]
                if isinstance(outcome, Exception):
                    raise outcome
                return _Resp(json_mod.dumps(outcome).encode())

        return _Opener(), calls

    def test_usage_alt_names_and_list_content(self):
        import briefscout.llm as llm_mod
        client = self._client({"BRIEFSCOUT_API_KEY": "k"})
        opener, _ = self._fake_opener([{
            "id": "r1", "model": "m-x",
            "choices": [{"finish_reason": "stop", "message": {
                "content": [{"type": "text", "text": "hello "},
                            {"type": "text", "text": "world"}]}}],
            "usage": {"input_tokens": 11, "output_tokens": 7},
        }])
        with mock.patch.object(llm_mod, "_OPENER", opener):
            reply = client.chat("s", "u")
        self.assertEqual(reply.text, "hello world")
        self.assertEqual((reply.input_tokens, reply.output_tokens), (11, 7))

    def test_429_retry_after_then_success(self):
        import email.message
        import urllib.error
        import briefscout.llm as llm_mod
        client = self._client({"BRIEFSCOUT_API_KEY": "k"})
        headers = email.message.Message()
        headers["Retry-After"] = "2"
        limited = urllib.error.HTTPError(
            "https://api.groq.com", 429, "slow down", headers, None)
        opener, calls = self._fake_opener([limited, {
            "choices": [{"message": {"content": "ok"}}],
            "usage": {"prompt_tokens": 3, "completion_tokens": 1},
        }])
        with mock.patch.object(llm_mod, "_OPENER", opener), \
                mock.patch.object(llm_mod.time, "sleep") as slept:
            reply = client.chat("s", "u")
        self.assertEqual(reply.text, "ok")
        self.assertEqual(len(calls), 2)
        slept.assert_called_once_with(2.0)

    def test_429_without_retry_after_not_retried(self):
        import urllib.error
        import briefscout.llm as llm_mod
        client = self._client({"BRIEFSCOUT_API_KEY": "k"})
        limited = urllib.error.HTTPError(
            "https://api.groq.com", 429, "slow down", None, None)
        opener, calls = self._fake_opener([limited])
        with mock.patch.object(llm_mod, "_OPENER", opener):
            with self.assertRaises(RuntimeError):
                client.chat("s", "u")
        self.assertEqual(len(calls), 1)


class TestR59LocalFixes20261227(unittest.TestCase):
    """R59: scheme-variant dedupe promised by _url_key docstring, and
    fetch Retry-After in HTTP-date form (RFC 9110)."""

    def test_url_key_scheme_variant_dedupes(self):
        from briefscout.agent import _url_key
        self.assertEqual(_url_key("http://example.org/a"),
                         _url_key("https://example.org/a"))
        self.assertEqual(_url_key("http://example.org:80/a#x"),
                         _url_key("https://example.org:443/a"))
        # Explicit non-default port = different service, stays distinct.
        self.assertNotEqual(_url_key("http://example.org:8080/a"),
                            _url_key("https://example.org:8080/a"))

    def test_fetch_retry_after_http_date_honored(self):
        import datetime
        import email.message
        import email.utils
        import urllib.error
        import briefscout.tools as tools
        future = datetime.datetime.now(
            datetime.timezone.utc) + datetime.timedelta(seconds=4)
        headers = email.message.Message()
        headers["Retry-After"] = email.utils.format_datetime(
            future, usegmt=True)
        calls = []

        def fake_download(url, timeout=15.0):
            calls.append(url)
            if len(calls) == 1:
                raise urllib.error.HTTPError(url, 429, "slow", headers, None)
            return "<html><body>hello world text</body></html>"

        with mock.patch.object(tools, "_download", fake_download), \
                mock.patch.object(tools.time, "sleep") as slept:
            out = tools.fetch_page("https://example.org/a", "v2")
        self.assertIn("hello world", out)
        slept.assert_called_once()
        wait = slept.call_args[0][0]
        self.assertGreater(wait, 2.0)  # ~4s hint, not the 1.0s default
        self.assertLessEqual(wait, 5.0)


if __name__ == "__main__":
    unittest.main()
