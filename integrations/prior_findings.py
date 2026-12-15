"""Retrieve scoped historical findings for an active research question."""
import hashlib
import json
import re
from bisect import bisect_left
from collections import Counter, defaultdict
from math import log1p

from integrations import lineage, observations, user_context
from integrations.legacy import scientific

WORD = re.compile(r"[^\W_]+")
STOPWORDS = {
    "a", "an", "the", "of", "on", "to", "for", "and", "in", "is", "what",
    "find", "prove", "determine", "problem", "show", "with", "that", "this",
}


def terms(text):
    return set(WORD.findall(text.casefold())) - STOPWORDS


SUPPORTED = {"partial", "conditional", "verified"}
NOTICES = {
    "withdrawn_finding": (
        "A registered recheck withdrew support for this candidate. Inspect the recorded "
        "attempt, recheck and inputs before reusing the method for this objective."
    ),
    "candidate_diagnostic": (
        "The registered verifier returned this observation for the submitted certificate. "
        "Inspect that attempt before drawing a conclusion about other candidates."
    ),
}
# A second matching word supports transfer only when it identifies something about the subject.
FUNCTION_WORDS = set("at by from into as when where how who which why can could does do did may "
                     "would should will be been was were are has have had an any its their these those "
                     "my us i they he she me we you them your our if much many there than only "
                     "need want please get give using find locate retrieve according".split())
DIAGNOSTIC_GENERIC = FUNCTION_WORDS | set("failed failure rejected invalid error unresolved check checked "
                                          "candidate certificate attempt method test result construct study "
                                          "investigate evaluate analyze compute classify understand".split())


SMALL_COUNTS = {name: str(n) for n, name in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
    "fifteen sixteen seventeen eighteen nineteen twenty".split())}


def focus_terms(text):
    """Keep short labels and neighbours, dropping common English question words."""
    words = [word for word in WORD.findall(re.sub(r"['’]s\b", "", text.casefold()))
             if word not in DIAGNOSTIC_GENERIC and word not in STOPWORDS]
    # Preserve labels like "row 12". Pairing a term with its neighbour
    # distinguishes it from the same integer elsewhere in an objective.
    words = [word[:-1] if len(word) > 4 and word.isalpha() and word.endswith("s")
             and not word.endswith(("ss","us","is")) else word for word in words]
    words = [SMALL_COUNTS.get(w, w) for w in words]
    return set(words), set(zip(words, words[1:]))


def dimensions(text):
    """Distinguish explicit counts in 'three-axis' or '9-dimensional' descriptions."""
    tags = {}
    for previous, value, unit in re.findall(r"\b(?:(\w+)-\s+(?:and|or)\s+)?(\w+)-(\w+)\b", text.casefold()):
        for count in (previous, value):
            count = SMALL_COUNTS.get(count, count)
            if count.isdecimal():
                tags.setdefault(unit, set()).add(count)
    return tags


def registered(check, config, response):
    """Test the actual scope used by this certificate, including calibration inputs."""
    hashes = check.get("evidence_sha256")
    try:
        files = lineage.files(config, response)
    except (KeyError, TypeError, ValueError, AttributeError):
        return False
    if not isinstance(files, list) or not all(isinstance(name, str) for name in files):
        return False
    return isinstance(hashes, dict) and bool(hashes) and set(hashes) == set(files) and all(
        isinstance(name, str) and name and isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest)
        for name, digest in hashes.items()
    )


def checked_attempts(peer):
    """Yield the last saved check; retain a locator when a registered finding lost support."""
    history = peer["history"]
    revisions = peer.get("configuration_history", []) + [peer]
    boundaries = [item.get("attempts") for item in revisions[:-1]] if peer.get("rechecks") else []
    known_boundaries = all(type(n) is int and n >= 0 for n in boundaries)

    def configuration(revision):
        if type(revision) is int and 0 <= revision < len(revisions):
            return revisions[revision].get("config", {})
        return {}

    latest = {}
    supported = {}
    for position, record in enumerate(peer.get("rechecks", []), 1):
        number = record["attempt"]
        if type(number) is not int or not 1 <= number <= len(history):
            continue
        earlier = latest.get(number)
        if earlier:
            _, prior, revision = earlier
        else:
            prior = history[number - 1]["check"]
            revision = bisect_left(boundaries, number) if known_boundaries else None
        if prior["status"] in SUPPORTED:
            supported[number] = prior, revision
        latest[number] = position, record["check"], record.get("revision")
    for number, attempt in enumerate(history, 1):
        position, check, revision = latest.get(number, (None, attempt["check"], None))
        if check["status"] in SUPPORTED:
            yield number, attempt, check, position, None
            continue
        if check["status"] != "unresolved":
            continue
        if number in supported:
            prior, earlier_revision = supported[number]
            claim = prior.get("verified_claim")
            if (isinstance(claim, str) and claim.strip()
                    and registered(prior, configuration(earlier_revision), attempt["response"])
                    and registered(check, configuration(revision), attempt["response"])):
                yield number, attempt, check, position, claim[:800]
                continue
        if "evidence_sha256" in check and registered(check, peer.get("config", {}), attempt["response"]):
            yield number, attempt, check, position, None


def affected_claims(peer, number, query):
    """Point to a directly affected registered calculation without quoting its old value."""
    cfg = peer.get("config", {})
    groups = cfg.get("evidence_groups")
    if not groups:
        return []
    import xfactor
    lookup = xfactor.attempt_checks(peer)
    found = []
    for i, entry in enumerate(peer["history"][number:], number+1):
        answer = entry["response"]
        cert = answer.get("certificate")
        parents = answer.get("depends_on")
        if (not isinstance(cert, dict) or not isinstance(parents, list) or number not in parents
                or user_context.affects(peer, i)):
            continue
        group = cert.get("evidence_group")
        if not isinstance(group, str) or not (query & terms(group)) - DIAGNOSTIC_GENERIC:
            continue
        check, owner = lookup(i)
        pins = check.get("dependency_sha256")
        if (owner is peer and check.get("status") in SUPPORTED and isinstance(pins, dict) and str(number) in pins
                and registered(check, cfg, answer)):
            found.append(i)
            if len(found) == 3:
                break
    return found


def historical_lead(path, objective, number, finding, check, sources, **scope):
    evidence = {"status": "unresolved", "historical_status": check["status"],
                "detail": "Historical checker finding. Recheck the certificate and assumptions for this objective."}
    evidence.update(observations.qualification_preview(check))
    if "assumptions_preview" in evidence:
        evidence["detail"] += " The premise preview is incomplete. Read the full assumptions in the source record."
    return {"objective": objective[:500], "prior_claim": finding, "attempt": number,
            "evidence": evidence, "sources": sources[:4], "record": str(path), **scope}


def claim_scope(lead):
    evidence = lead["evidence"]
    if "assumptions" in evidence:
        premises = json.dumps(evidence["assumptions"], sort_keys=True, separators=(",", ":"))
    elif evidence.get("assumptions_unrecorded"):
        premises = (lead["record"], lead["attempt"])
    else:
        premises = evidence.get("assumptions_sha256")
    return (" ".join(lead["prior_claim"].casefold().split()), premises,
            evidence.get("recorded_detail_sha256") or evidence.get("recorded_detail"))


def locator(lead):
    return lead["record"], lead["attempt"]


def distinguish(ranked, details, words, phrases, compare):
    """Match repeated settings such as site and season in a series of measurements."""
    if len(ranked) < 2 or any(row[2].get("affected_attempts") for row in ranked):
        return ranked

    # Infer alternatives from repeated phrases near the first finding. Two values
    # can describe the same record, in which case they need not be alternatives.
    first = details[locator(ranked[0][2])][1]
    contexts, records = defaultdict(Counter), defaultdict(set)
    for key, (_, terms, pairs, *_) in details.items():
        if 3 * len(first & terms) < max(len(first), len(terms)):
            continue
        for word in terms:
            records[word].add(key)
        for left, right in pairs:
            contexts["before", right][left] += 1
            contexts["after", left][right] += 1

    required, alternatives = set(), set()
    for (position, neighbor), counts in contexts.items():
        if neighbor.isdecimal() or len(counts) < 2:
            continue
        numbers = set()
        for word in words & counts.keys():
            if counts[word] < 2:
                continue
            if word.isdecimal():
                # Keep the unit. An isolated number can be part of an answer.
                if (position == "before" and (word, neighbor) in phrases
                        and any(w != word and w.isdecimal() for w in counts)):
                    numbers.add(word)
                continue
            for other, count in counts.items():
                if count >= 2 and not other.isdecimal() and records[word].isdisjoint(records[other]):
                    required.add(word)
                    if other in words:
                        alternatives.add(word)
        if len(numbers) > 1:
            alternatives.add(neighbor)
        else:
            required.update((n, neighbor) for n in numbers)
    required -= alternatives
    if not required and not alternatives:
        return ranked

    def match(row):
        _, direct, adjacent, _, _, retired, _ = details[locator(row[2])]
        return (direct & words) | (adjacent & phrases) | retired

    def hits(row):
        return len(match(row) & required)

    best = max(map(hits, ranked))
    multiple = bool(compare or alternatives)
    if best < len(required) and not multiple:
        return []
    if best:
        ranked = [r for r in ranked if hits(r) >= best - int(multiple)]
    # Comparisons can name several settings from a single run. Use the three
    # available places to cover different parts of the question.
    if compare and len(required | alternatives) >= 2:
        seen = set()
        for i in range(min(len(ranked), 3)):
            j = max(range(i, len(ranked)),
                    key=lambda k: ranked[k][0][0] + hits(ranked[k]) + len(match(ranked[k]) - seen))
            ranked.insert(i, ranked.pop(j))
            seen.update(match(ranked[i]))
    return ranked


def related_findings(peers, objective, supplementary=None, attempt_receipt=None, *, context_note=None, legacy_labels=False):
    query = terms(re.sub(r"['’]s\b", "", objective.casefold()))
    if not query:
        return []
    # Researcher notes may contain an incorrect or unrelated claim. Use the latest
    # note only within the original subject. Never import the note as evidence.
    note_text = context_note[1] if context_note else ""
    note_terms = terms(note_text) - query - DIAGNOSTIC_GENERIC
    focus, pairs = focus_terms(objective)
    note, note_pairs = focus_terms(note_text)
    note -= focus
    ask = (objective + " " + note_text).casefold()
    compare = re.search(r"\b(compare|both|versus|vs|all (?:two|three)|together|rank|combine[ds]?|"
                        r"total|pool|apart|add|by how much|differ(?:s|ences?)?|altogether|more|fewer)\b", ask)
    # One subject word alone cannot distinguish intermediate steps in the
    # same run. Keep the best one, plus distinct premises and corrections.
    alternatives = compare or len(focus) + len(note) >= 2
    tags = dimensions(objective)
    failures = re.search(r"\b(fail\w*|reject\w*|withdr\w*|lost|why|wrong|violat\w*|recheck|"
                         r"problem with|mistake\w*|discrepanc\w*|inconsistent|breakdown|break down)\b", ask)
    # Retain only query terms shared with a withdrawn statement, never the answer.
    retired_relevance = {}
    group_match = {}
    invalidated = {}

    def relevant(goal_match, finding_match):
        # A lone word in a long question can just be a coincidence. Keep
        # short searches and a term shared by both the subject and finding.
        exact = (goal_match | finding_match) - DIAGNOSTIC_GENERIC
        return len(focus) <= 3 or len(exact) >= 2 or bool(exact & goal_match & finding_match)

    focused = None
    candidates = []
    for path, peer in peers:
        try:
            historical_only = peer.get("_external_knowledge", False)
            goal = peer["objective"]
            # The ranker only uses terms shared with the query.
            shared_objective = query.intersection(WORD.findall(goal.casefold()))
            matches = []
            def usable(number, check, response):
                # External grants cover the ledger alone. Never open its referenced disk paths.
                if historical_only:
                    return "depends_on" not in response
                if ("depends_on" not in response and not peer.get("config", {}).get("evidence_groups")
                        and not (attempt_receipt and check.get("evidence_sha256"))):
                    return True
                try:
                    return (attempt_receipt is not None and response.get("certificate") is not None
                            and attempt_receipt(peer, number)["evidence_status"] == "current")
                except (ValueError, OSError, RecursionError):
                    # An invalid group on one check must not suppress the remaining records.
                    return False

            for number, attempt, check, recheck, retired in checked_attempts(peer):
                if user_context.affects(peer, number):
                    continue
                if retired is not None:
                    # Match on the checker's observations, never on an unchecked proposed method.
                    finding = check["detail"][:800]
                    shared = query & terms(finding + " " + retired)
                    if (shared - FUNCTION_WORDS and len((shared | shared_objective) - FUNCTION_WORDS) >= 2
                            and usable(number, check, attempt["response"])):
                        affected = affected_claims(peer, number, query) if not historical_only else []
                        lead = historical_lead(path, goal, number, finding, check, [],
                                               kind="withdrawn_finding", recheck=recheck)
                        lead["evidence"]["detail"] = NOTICES["withdrawn_finding"]
                        request_id = attempt["response"].get("request_id")
                        if isinstance(request_id, str) and request_id:
                            lead["request_id"] = request_id[:200]
                        if affected:
                            lead["affected_attempts"] = affected
                            invalidated[locator(lead)] = {
                                peer["history"][i-1]["response"]["certificate"]["evidence_group"]: i
                                for i in affected
                            }
                        words, adjacent = focus_terms(retired)
                        retired_relevance[locator(lead)] = focus & words, pairs & adjacent
                        matches.append((shared | shared_objective, lead))
                    continue
                if check["status"] == "unresolved":
                    response = attempt["response"]
                    if (isinstance(check.get("verifier_controls"), dict) and "failed_case" in check["verifier_controls"]):
                        continue
                    if (historical_only or attempt_receipt is None
                            or response.get("certificate") is None or "tool_call" in response
                            or not shared_objective - DIAGNOSTIC_GENERIC):
                        continue
                    finding = check["detail"][:800]
                    finding_terms = terms(finding)
                    shared = query & finding_terms
                    # When the route is named in the goal, prefer an independent subject word as its anchor.
                    subject = terms(goal) - DIAGNOSTIC_GENERIC
                    anchors = subject - finding_terms or subject
                    note_match = note_terms & finding_terms
                    ordinary = len(shared - DIAGNOSTIC_GENERIC) >= 2
                    anchored = len(shared_objective - DIAGNOSTIC_GENERIC) >= 2
                    # Distinguish close variants by a named count or a separate
                    # detail from the failure, even if the subject is repeated.
                    specific = (failures and ordinary and
                                ((anchored and shared - subject - DIAGNOSTIC_GENERIC)
                                 or any(w.isdecimal() for w, _ in pairs & focus_terms(finding)[1])))
                    if ((not specific and not query & anchors and not (anchored and len(note_match) >= 2))
                            or (not ordinary and len(note_match) < 2)):
                        continue
                    try:
                        receipt = attempt_receipt(peer, number)
                    except (ValueError, OSError, RecursionError):
                        continue
                    if receipt["evidence_status"] != "current" or receipt["effective_check"] != scientific(check):
                        continue
                    lead = historical_lead(path, goal, number, finding, check, [],
                                           kind="candidate_diagnostic", request_id=receipt["request_id"])
                    if recheck is not None:
                        lead["recheck"] = recheck
                    lead["evidence"]["detail"] = NOTICES["candidate_diagnostic"]
                    if ordinary or anchored:
                        matches.append((shared | shared_objective, lead))
                    if len(note_match) >= 2:
                        priority = (len(note_match), len(shared_objective - DIAGNOSTIC_GENERIC), number,
                                    finding, goal, str(path))
                        if focused is None or priority > focused[0]:
                            focused = (priority, lead)
                    continue
                # Old simple command runs stored an author's short label beside an
                # accepted result without a registered statement. Keep it identifiable
                # as a historical label. Rejected proposals are never retrieval leads.
                label = attempt["response"].get("claim") if legacy_labels and not historical_only else None
                legacy = (isinstance(label, str) and label.strip() and check["status"] == "verified"
                          and not check.get("verified_claim") and not check.get("evidence_sha256"))
                finding = (label if legacy else check.get("verified_claim") or check["detail"])[:800]
                finding_terms = query.intersection(WORD.findall(finding.casefold()))
                shared = shared_objective | finding_terms
                if (shared and relevant(shared_objective, finding_terms)
                        and usable(number, check, attempt["response"])):
                    lead = historical_lead(path, goal, number, finding, check,
                                           [] if historical_only else attempt["response"].get("sources", []))
                    # A registered evidence group can name the requested output
                    # (e.g. storage) even when the statement only gives units.
                    cert = attempt["response"].get("certificate")
                    group = cert.get("evidence_group") if isinstance(cert, dict) else None
                    cfg = peer.get("config", {})
                    if (not historical_only and isinstance(group, str)
                            and group in (cfg.get("evidence_groups") or {})
                            and any(w.isalpha() for w in query & terms(group) - DIAGNOSTIC_GENERIC)
                            and registered(check, cfg, attempt["response"])):
                        group_match[locator(lead)] = group
                    if legacy:
                        lead["claim_source"] = "model_reported_label"
                    if recheck is not None:
                        lead["recheck"] = recheck
                    if (historical_only or recheck is not None) and isinstance(attempt["response"].get("request_id"), str):
                        lead["request_id"] = attempt["response"]["request_id"][:200]
                    if "assumptions" in lead["evidence"]:
                        shared |= query & terms(json.dumps(lead["evidence"]["assumptions"], ensure_ascii=False))
                    matches.append((shared, lead))
            if (not historical_only and not matches and shared_objective
                    and relevant(shared_objective, set())
                    and not user_context.affects(peer, len(peer["history"]))):
                last = peer["history"][-1]
                number = len(peer["history"])
                rechecks = peer.get("rechecks", [])
                position = next((i for i in range(len(rechecks), 0, -1) if rechecks[i-1]["attempt"] == number), None)
                latest = rechecks[position-1]["check"] if position else last["check"]
                response = last["response"]
                if usable(number, latest, response) and (latest["status"] != "unresolved" or
                        (response.get("certificate") is None and "tool_call" not in response
                         and not peer.get("config", {}).get("verifier") and "evidence_sha256" not in latest)):
                    lead = historical_lead(path, goal, number, latest["detail"][:800],
                                           latest, response.get("sources", []))
                    if position is not None:
                        lead["recheck"] = position
                        if isinstance(response.get("request_id"), str):
                            lead["request_id"] = response["request_id"][:200]
                    matches.append((shared_objective, lead))
            if supplementary is not None and not historical_only:
                for shared, source, record in supplementary(path, peer, query):
                    if user_context.affects(peer, record["attempt"]):
                        continue
                    check = record["check"]
                    lead = historical_lead(source, goal, record["attempt"], check["verified_claim"][:800],
                                           check, [], scope=record["scope"],
                                           request_id=record["response"]["request_id"])
                    matches.append((shared | shared_objective, lead))
            if matches:
                anchored = not historical_only and len(shared_objective - DIAGNOSTIC_GENERIC) >= 2
                candidates.append((path, matches, anchored))
        except (KeyError, TypeError, AttributeError):
            continue

    # Measure selectivity over eligible statements, never paths or private material.
    details, frequency = {}, Counter()
    for path, matches, _ in candidates:
        subject = focus_terms(matches[0][1]["objective"])[0]
        for _, lead in matches:
            direct, adjacent = focus_terms(lead["prior_claim"])
            assumptions = lead["evidence"].get("assumptions")
            premise, linked = (focus_terms(json.dumps(assumptions, ensure_ascii=False))
                               if assumptions else (set(), set()))
            retired, joined = retired_relevance.get(locator(lead), (set(), set()))
            details[locator(lead)] = subject, direct, adjacent, premise, linked, retired, joined
            frequency.update(subject | direct | premise | retired)

    weights = {word: log1p(len(details) / count) for word, count in frequency.items()}

    def value(words):
        return sum(weights[w] for w in sorted(words))

    def different_size(lead):
        if not tags:
            return False
        stated = dimensions(lead["objective"] + " " + lead["prior_claim"])
        return any(unit in stated and stated[unit].isdisjoint(values) for unit, values in tags.items())

    ranked = []
    for path, matches, anchored in candidates:
        subject = details[locator(matches[0][1])][0]
        covered = set(subject)
        if compare:
            for _, row in matches:
                if not row.get("kind"):
                    covered.update(details[locator(row)][1])
        scored = []
        for _, lead in matches:
            key = locator(lead)
            _, direct, adjacent, premise, linked, retired, joined = details[key]
            observed = focus & (direct | covered | premise | retired)
            if different_size(lead):
                continue
            # A note may distinguish close variants once the question anchors the topic.
            overlap = note & (direct | premise) if (anchored or len(observed) >= 2) and "scope" not in lead else set()
            phrases = pairs & adjacent
            if (len(focus) >= 6 and len(observed) * (3 if compare else 2) < len(focus) and not overlap
                    and not any(a not in subject and b not in subject for a, b in phrases)):
                continue
            # Value a number in its local context more than a loose number in an answer.
            local = max(value(focus & direct) + 2 * (len(phrases) + sum(a.isdecimal() for a, _ in phrases)),
                        value(retired) + 2 * len(joined))
            order = local + .75 * (value((focus - direct) & premise) + 2 * len((pairs - adjacent) & linked)
                                    + value(focus & subject))
            if key in group_match:
                order += 4
            elif lead.get("affected_attempts"):
                order += 2
            if overlap:
                order += 2 * value(overlap & direct) + value(overlap - direct) + 4 * len(note_pairs & adjacent)
            if (failures and "kind" not in lead) or (not failures and lead.get("kind") == "candidate_diagnostic"):
                order *= .5
            order /= 1 + len(direct) / 20 + len(premise) / 80
            rank = (order, bool(lead.get("affected_attempts")), local,
                    lead["evidence"]["historical_status"] in SUPPORTED, lead["attempt"])
            scored.append((rank, lead, focus & premise, overlap))
        if not scored:
            continue
        key, best, primary, overlap = max(scored, key=lambda row: row[0])
        warning = None
        if locator(best) in invalidated and not failures:
            # A correction can produce a new checked answer for the requested
            # group. Prefer that answer but keep the warning as a separate lead.
            blocked = invalidated[locator(best)]
            replacements = [row for row in scored
                            if (name := group_match.get(locator(row[1]))) in blocked
                            and row[1]["attempt"] > blocked[name]]
            if replacements:
                warning = best
                key, best, primary, overlap = max(replacements, key=lambda row: row[0])
        if overlap:
            best["context_note"] = context_note[0]
        ranked.append((key, str(path), best, matches))
        for score, other, words, _ in scored:
            different = bool(primary - words and words - primary)
            if other is warning:
                ranked.append(((key[0]*0.85, *score[1:]), str(path), other, []))
            elif other is not best and (different or (
                    alternatives and other["attempt"] != best["attempt"] and score[0] > 0
                    and score[0] >= key[0] * (1/3 if compare else .8))):
                ranked.append(((score[0] * (1 if compare else .85), *score[1:]), str(path), other, []))

    def evidence_order(row):
        # Filenames and creation order are arbitrary after a project move.
        rank, path, lead = row[:3]
        return rank, lead["prior_claim"], lead["objective"], path

    ranked.sort(key=evidence_order, reverse=True)
    if not failures:
        if context_note and not any(row[2].get("context_note") for row in ranked):
            note, note_pairs = set(), set()
        # A threshold tests an answer. It need not be the measured value.
        settings = pairs | note_pairs
        for limit in re.findall(r"(?:[<>≤≥]=?|\b(?:above|below|exceed\w*|than|at most|at least)\b)"
                                r"\s*[+-]?\s*(\w+(?:\.\d+)?(?:-|\s+)\w+)", ask):
            settings -= focus_terms(limit)[1]
        ranked = distinguish(ranked, details, focus | note, settings, compare)
    leads = []
    distinct = set()
    for _, _, lead, _ in ranked:
        key = (lead.get("kind"), lead["evidence"]["historical_status"], claim_scope(lead))
        if key not in distinct:
            distinct.add(key)
            leads.append(lead)
        if len(leads) == 3:
            break

    # Fill spare slots with distinct premises for the same finding or a supplementary check.
    seen = {claim_scope(lead) for lead in leads}
    companions = []
    for _, path, lead, matches in ranked:
        if len(leads) == 3:
            break
        if lead not in leads or lead["evidence"]["historical_status"] not in SUPPORTED:
            continue
        winner_scope = claim_scope(lead)
        for match in matches:
            other = match[1]
            scope = claim_scope(other)
            supplementary_pair = other["attempt"] == lead["attempt"] and ("scope" in other) != ("scope" in lead)
            different_premises = scope[0] == winner_scope[0] and scope != winner_scope
            if (scope not in seen and not different_size(other) and other["evidence"]["historical_status"] in SUPPORTED
                    and (different_premises or (supplementary_pair and
                         (query & terms(other["prior_claim"])) - FUNCTION_WORDS))):
                companions.append((len(match[0]), path, other))
    for _, _, other in sorted(companions, key=evidence_order, reverse=True):
        scope = claim_scope(other)
        if scope not in seen:
            seen.add(scope)
            leads.append(other)
            if len(leads) == 3:
                break
    if focused:
        _, best = focused
        if best not in leads and not different_size(best):
            # Reserve one slot for a scoped diagnostic from the latest note.
            return [*leads[:2], dict(best, context_note=context_note[0])]
    return leads


def preview(lead, claim):
    evidence = lead["evidence"]
    row = dict(attempt=lead["attempt"], kind=lead.get("kind", evidence["historical_status"]),
               text=claim[:observations.PREVIEW_CHARS])
    if len(row["text"]) < len(claim):
        row["preview"] = True
    if "recheck" in lead:
        row["recheck"] = lead["recheck"]
    row.update((k, v) for k, v in evidence.items() if k.startswith(("assumptions", "recorded_detail")))
    return row


def reference(lead, record):
    key = json.dumps([lead, record], sort_keys=True, allow_nan=False, separators=(",", ":"))
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def current_records(peers, receipt, required=None, *, terms=None, pick=None):
    """Only active, locally registered certificates. Rebuild on every read."""
    for path, peer in peers:
        if peer.get("_external_knowledge"):
            continue
        try:
            for number, attempt, check, recheck, retired in checked_attempts(peer):
                response = attempt["response"]
                if ("tool_call" in response or response.get("certificate") is None
                        or user_context.affects(peer, number)
                        or not registered(check, peer["config"], response)):
                    continue
                kind = None
                if check["status"] == "unresolved":
                    controls = check.get("verifier_controls")
                    if isinstance(controls, dict) and "failed_case" in controls:
                        continue
                    kind = "withdrawn_finding" if retired else "candidate_diagnostic"
                claim = check["detail"] if kind else check.get("verified_claim") or check["detail"]
                lead = historical_lead(path, peer["objective"], number, claim[:800], check,
                                       [] if kind else response.get("sources", []))
                if kind:
                    lead["kind"] = kind
                    lead["evidence"]["detail"] = NOTICES[kind]
                if recheck is not None:
                    lead["recheck"] = recheck
                # Matching can remove a row, but only a fresh receipt can admit it.
                if required and not contains_words(lead, required):
                    continue
                row = None
                score = 1
                if pick is not None:
                    # Compute the reference this record would have if still current.
                    # A match only merits checking the actual evidence below.
                    if kind or recheck is not None:
                        lead["request_id"] = response["request_id"]
                    possible = observations.receipt_fields(peer["objective"], number, response, "current",
                                                           scientific(check), recheck)
                    if reference(lead, possible) not in pick:
                        continue
                else:
                    row = preview(lead, claim)
                    if terms is not None:
                        score = priority(terms, lead["objective"], row)
                        if not score:
                            continue
                try:
                    current = receipt(peer, number)
                except (ValueError, OSError, RecursionError):
                    continue
                if (current["evidence_status"] != "current" or current["effective_check"] != scientific(check)
                        or current.get("recheck") != recheck):
                    continue
                if recheck is not None or kind:
                    lead["request_id"] = current["request_id"]
                # A choice from an old listing cannot silently refer to a different
                # certificate, input digest, premise or assessment on a later read.
                yield reference(lead, current), lead, row, score
        except (KeyError, TypeError, AttributeError, ValueError, RecursionError):
            continue


def priority(terms, objective, row):
    """Prefer words in the finding, then its subject and adjacent terms."""
    tokens, pairs = terms
    note = "reassessed" if "recheck" in row else ""
    fields = [row["text"], row["kind"]]
    if "recorded_detail" in row:
        fields.append(row["recorded_detail"])
    if "assumptions" in row:
        fields.append(json.dumps(row["assumptions"], ensure_ascii=False, sort_keys=True))
    direct, links = focus_terms(" ".join(fields + [note]))
    subject, adjacent = focus_terms(objective)
    return (2 * len(tokens & direct) + len(tokens & (subject - direct))
            + len(pairs & (links | adjacent)))


def contains_words(lead, required):
    """Search only scientific fields available through the selected public lead."""
    evidence = lead["evidence"]
    fields = [lead["objective"], lead["prior_claim"], evidence["historical_status"]]
    if "recheck" in lead:
        fields.append("reassessed")
    if "recorded_detail" in evidence:
        fields.append(evidence["recorded_detail"])
    if "assumptions" in evidence:
        fields.append(json.dumps(evidence["assumptions"], ensure_ascii=False))
    if "assumptions_preview" in evidence:
        fields.append(evidence["assumptions_preview"])
    return required.issubset(WORD.findall(" ".join(fields).casefold()))


def browse(peers, receipt, *, query="", page=1, pick=None, literal=False):
    """Page through findings or resolve a small set of explicit choices."""
    if (page < 1 or pick is not None and
            (query or page != 1 or not 1 <= len(pick) <= 3 or len(set(pick)) != len(pick))):
        raise ValueError("Use a positive page number or select one to three different references")
    if query and not query.strip():
        raise ValueError("Specify a search question or omit it to browse all findings")
    terms = required = None
    if literal:
        required = set(WORD.findall(query.casefold()))
        if not required or pick is not None:
            raise ValueError("Use --find with one or more words")
    elif query:
        terms = focus_terms(query)
    limit = observations.CATALOG_ENTRIES if query else 24
    first = (page - 1) * limit
    matches, selected = [], {}
    for ref, lead, row, score in current_records(peers, receipt, required, terms=terms, pick=pick):
        if pick is not None:
            if ref in pick:
                if ref in selected:
                    raise ValueError("Ambiguous reference, refresh the listing")
                selected[ref] = lead
            continue
        matches.append((score, lead["record"], lead["objective"], dict(ref=ref, **row)))
    if pick is not None:
        if len(selected) != len(pick):
            raise ValueError("Reference unavailable or changed. Refresh with --browse.")
        return [selected[k] for k in pick]
    pages = max(1, (len(matches) + limit - 1) // limit)
    if page > pages:
        raise ValueError("Page out of range")
    if query and not literal:
        matches.sort(key=lambda m: m[0], reverse=True)
    groups = []
    previous = None
    for _, path, objective, row in matches[first:first + limit]:
        if path != previous:
            groups.append(dict(objective=objective, findings=[]))
            previous = path
        groups[-1]["findings"].append(row)
    return dict(status="unresolved", page=page, pages=pages, matches=len(matches),
                detail="Historical leads from registered local checks. Use --pick REF to inspect before reuse.",
                runs=groups)
