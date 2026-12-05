"""Compare local tutor selection and exercise its HTTP revision path."""

import json
import subprocess
import sys
import unittest
from html.parser import HTMLParser

import test_study as desk
from integrations import study_tutor
import test_study_followups


class TutorForm(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.open_focuses = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == "details" and ("open", None) in attrs:
            self.open_focuses.append(attrs)


class Tutor(unittest.TestCase):
    setUp = desk.Study.setUp
    page = desk.Study.page
    submit = desk.Study.submit
    enter_transfer = test_study_followups.RelatedPractice.enter_transfer
    checked_mean = test_study_followups.RelatedPractice.checked_mean

    def test_comparative_selection(self):
        # Held-out wording assessed against the concepts, before running the selectors.
        # An isolated or negated phrase describes a focus without establishing a verdict.
        cases = [
            ("Our team found a route of cost 7, so it might be optimal.", 0),
            ("A FEASIBLE ROUTE proves at least that the delivery can be completed.", 0),
            ("The lower bound cannot follow just from the displayed path.", 1),
            ('I don’t think “edge inequalities” have been summed yet.', 1),
            ("The route looks feasible. It costs seven.", None),
            ("The edge was traversed. The inequalities seem suspicious.", None),
            ("A feasible route plus a potential difference.", None),
            ("Seven is possible; maybe every alternative is more expensive.", None),
            ("The witness rules out nothing cheaper on its own.", 0),
            ("Subtract its starting label from its ending label.", 1),
        ]
        rules = study_tutor.ROUTE_PROMPTS

        def loose_words(response):
            words = set(study_tutor.tokens(response))
            found = [
                i for i, row in enumerate(rules)
                if any(set(study_tutor.tokens(phrase)) <= words for phrase in row["phrases"])
            ]
            return found[0] if len(found) == 1 else None

        def selected(response):
            match = study_tutor.select(rules, response)
            return match[0] if match else None

        scores = []
        for choose in (lambda response: None, loose_words, selected):
            picks = [(choose(response), expected) for response, expected in cases]
            scores.append((
                sum(pick is not None and pick == expected for pick, expected in picks),
                sum(pick is not None and pick != expected for pick, expected in picks),
                sum(pick is None and expected is not None for pick, expected in picks),
            ))
        self.assertEqual(scores, [(0, 0, 6), (4, 2, 2), (4, 0, 2)])

    def test_route_matches_two_distinct_focuses_and_accepts_revision(self):
        path = "study/2"
        state_bytes = self.state.read_bytes()
        before = self.page(path)
        self.assertIn('name="tutor"', before)
        self.assertNotIn("How the potentials give a lower bound", before)
        self.submit(path, "answer/2", answer="A FEASIBLE ROUTE solves the problem outright.", tutor="yes")
        compared = self.page(path)
        self.assertIn("Your response mentions “a feasible route”.", compared)
        self.assertIn('<details open><summary>What a single route establishes', compared)
        self.assertNotIn("A feasible route provides an upper bound", compared)
        self.assertNotIn("incorrect reasoning", compared)
        self.submit(path, "revise/2", focus="0", answer="It gives an upper bound only.")
        revised = self.page(path)
        self.assertIn("It gives an upper bound only.", revised)
        self.assertIn("A feasible route provides an upper bound", revised)
        self.assertNotIn('action="revise/2"', revised)
        self.assertEqual(self.web.exchange("revise/2", dict(desk.Form(revised).values,
                         focus="0", answer="Again."))[0], 409)
        self.submit(path, "reflect/2", rating="revisit")
        self.submit(path, "answer/2", answer="I don't understand the lower bound yet.", tutor="yes")
        potentials = self.page(path)
        self.assertIn('<details open><summary>How the potentials give a lower bound', potentials)
        self.assertNotIn('<details open><summary>What a single route establishes', potentials)
        self.assertEqual(self.state.read_bytes(), state_bytes)
        self.assertFalse(self.private.exists())

    def test_opt_out_and_ambiguous_manual_focus(self):
        path = "study/2"
        self.submit(path, "answer/2", answer="A feasible route and the lower bound establish the optimum.")
        compared = self.page(path)
        self.assertNotIn("Follow up on your reasoning", compared)
        self.assertEqual(self.web.exchange("revise/2", dict(desk.Form(compared).values,
                         focus="1", answer="Not requested."))[0], 409)
        self.submit(path, "reflect/2", rating="revisit")
        self.submit(path, "answer/2", answer="A feasible route and the lower bound establish the optimum.", tutor="yes")
        ambiguous = self.page(path)
        self.assertIn("Choose what you want to examine.", ambiguous)
        self.assertFalse(TutorForm(ambiguous).open_focuses)
        self.submit(path, "revise/2", focus="1", answer="The potential differences telescope along every path.")
        self.assertIn("the intermediate potentials cancel", self.page(path))

    def test_authored_tutor_uses_current_evidence_and_persists_revision(self):
        bench = self.checked_mean()
        exercise_path = bench / "exercise.json"
        exercise = json.loads(exercise_path.read_text())
        prompt = {
            "focus": "Account for both pours",
            "phrases": ["added the concentrations", "sum of the concentrations"],
            "question": "How many equal contributions are represented in this total?",
            "worked_answer": "Two equal volumes contribute, so divide the total by two.",
            "certificate_pointer": "/readings/g~1L~0sample/1",
        }
        exercise["reasoning_prompts"] = [prompt]
        exercise_path.write_text(json.dumps(exercise))
        self.recheck()
        self.assertIn('name="tutor"', self.enter_transfer("1"))
        self.submit(self.path, self.answer, answer="I added the concentrations.", number="1.25", tutor="yes")
        compared = self.page(self.path)
        self.assertIn('<details open><summary>Account for both pours', compared)
        self.assertIn("matches the expected value", compared)
        link = next(part.split('"', 1)[0] for part in compared.split('href="')[1:]
                    if "field=%2Freadings" in part).replace("&amp;", "&").split("#")[0]
        self.assertIn('<code>/readings/g~1L~0sample/1</code><pre>7</pre>', self.page(link))
        guard = desk.Form(compared).values
        self.assertEqual(self.web.exchange("save", {"consent": "yes"})[0], 303)
        self.submit(self.path, "revise/1", focus="0", answer="Each of the two volumes has equal weight.")
        self.web = desk.Transport(desk.study.Desk(self.run, lambda: self.now))
        self.assertIn(prompt["worked_answer"], self.page(self.path))
        exercise["reasoning_prompts"][0]["certificate_pointer"] = "/unknown"
        exercise_path.write_text(json.dumps(exercise))
        self.assertEqual(self.web.exchange(link)[0], 409)
        self.recheck()
        self.assertEqual(self.web.exchange("revise/1", dict(guard, answer="Stale", focus="0"))[0], 409)
        self.assertNotIn('name="tutor"', self.enter_transfer("1"))
        self.assertIn("Historical", self.page("history"))

    def recheck(self):
        subprocess.run([sys.executable, desk.ROOT / "xfactor.py", "recheck", self.run],
                       check=True, capture_output=True)


if __name__ == "__main__":
    unittest.main()
