"""Exact local measurements. No catalogue, answer key or external state is read."""

from fractions import Fraction
from itertools import product


def _whole(numerator, denominator=1):
    """All registered certificate units are integral. Refuse silent rounding."""
    quotient = Fraction(numerator, denominator)
    if quotient.denominator != 1:
        raise ArithmeticError("The selected certificate unit is too coarse.")
    return quotient.numerator


def _reject(reason):
    return {"status": "unresolved", "detail": reason}


def _judge(submitted, value, detail, claim, assumptions=None, failure=None):
    expected = _whole(value)
    if submitted != expected:
        if failure is not None and submitted == failure[0]:
            return _reject(failure[1])
        return _reject("The integer does not match the calculation. " + detail)
    result = {
        "status": "conditional" if assumptions else "partial",
        "detail": detail,
        "verified_claim": claim,
    }
    if assumptions:
        result["assumptions"] = assumptions
    return result


def _photometry(key, submitted, revised):
    if key == "s30":
        bias = sorted((108, 106, 110))[1]
        return _judge(
            submitted, bias,
            "The three zero-exposure readings are 108, 106 and 110 counts.",
            f"The Elm commissioning frames for Mica have a median readout bias of {bias} counts.",
        )

    if key == "u46":
        centroid, mark = 211, 213 if revised else 208
        offset = centroid - mark
        direction = "east" if offset > 0 else "west"
        return _judge(
            submitted, offset,
            f"The separate drift scan puts the centroid in column {centroid} and the fiducial "
            f"in column {mark}. Columns increase eastward.",
            f"The Juniper drift scan places Mica’s centroid {abs(offset)} pixels {direction} "
            "of the fiducial.",
            failure=(centroid - 208, "Juniper drift scan recheck failed for Mica. The corrected "
                     "fiducial column is east of the centroid, reversing the signed offset.")
            if revised else None,
        )

    reference_conditions = {
        "reference": "The comparison star has constant flux.",
        "throughput": "Throughput changes by the same factor for both stars.",
    }

    if key in ("t57", "e72"):
        first, second = 2000, 1440
        if key == "t57":
            delta = _whole(second, 15) - _whole(first, 20)
            return _judge(
                submitted, delta,
                "After local sky subtraction the target has 2000 counts in 20 seconds "
                "and 1440 in 15 seconds.",
                f"At Quarry, Mica’s sky-subtracted count rate falls by {-delta} counts per second.",
            )
        change = _whole(100 * (Fraction(second, 2000) / Fraction(first, 2500) - 1))
        return _judge(
            submitted, change,
            "Quarry net target-to-comparison ratios are 2000/2500 and 1440/2000. "
            "Use the first ratio as baseline.",
            f"Under stable reference conditions, Mica dims by {-change}% relative to "
            "the first Quarry exposure.",
            reference_conditions,
        )

    gross = (1360, 2100)
    background = tuple(_whole(12 * n, 48) for n in (640, 1440))
    net = tuple(n - sky for n, sky in zip(gross, background))
    reference = (2400, 3000)
    earlier, later = (Fraction(n, r) for n, r in zip(net, reference))

    def rate_change(counts):
        return _whole(counts[1], 30) - _whole(counts[0], 20)

    if key == "v14":
        delta = gross[1] - gross[0]
        return _judge(
            submitted, delta,
            "The aperture sums are 1360 and 2100 counts in exposure order.",
            f"Mica’s raw aperture sum rises by {delta} counts at Juniper.",
        )
    if key == "f41":
        percent = _whole(100 * (later / earlier - 1))
        return _judge(
            submitted, percent,
            "The ratios of net target to comparison counts are 1200/2400 and 1740/3000. "
            "Divide the second ratio by the first.",
            f"Under stable reference conditions, Mica brightens by {percent}% relative to "
            "the first Juniper exposure.",
            reference_conditions,
        )
    if key == "n53":
        return _judge(
            submitted, background[1],
            "Scale the 1440 annulus counts by the ratio of 12 aperture pixels to 48 sky pixels.",
            f"The Juniper sky estimate in Mica’s longer exposure is {background[1]} aperture counts.",
            failure=(1440, "Juniper sky transfer failed on Mica’s longer exposure. "
                     "The estimate assigns all 1440 annulus counts to a 12-pixel aperture "
                     "although the annulus covers 48 pixels."),
        )
    if key == "a29":
        delta = rate_change(gross)
        return _judge(
            submitted, delta,
            "Compare 2100 counts in 30 seconds with 1360 in 20 seconds, including sky.",
            f"Mica’s raw aperture count rate at Juniper rises by {delta} counts per second.",
        )
    if key == "j08":
        delta = rate_change(net)
        return _judge(
            submitted, delta,
            "Subtract the local sky using a quarter of each annulus sum. "
            "The surviving counts are 1200 in 20 seconds and 1740 in 30 seconds.",
            f"Mica’s sky-subtracted count rate at Juniper falls by {-delta} counts per second.",
        )
    if key == "l82":
        delta = _whole(100 * (later - earlier))
        return _judge(
            submitted, delta,
            "Subtract the earlier target-to-comparison ratio of 50% from the later ratio of 58%.",
            "At Juniper the ratio of Mica’s net counts to the comparison star’s increases by "
            f"{delta} percentage points.",
        )
    if key == "c65":
        delta = rate_change(reference)
        return _judge(
            submitted, delta,
            "Net reference counts are 2400 in 20 seconds and 3000 in 30 seconds.",
            f"The comparison star in Mica’s Juniper frames loses {-delta} counts per second "
            "after sky subtraction.",
        )
    return None


def _hydrology(key, submitted, revised):
    if key == "z16":
        loss = _whole(116 - 104, 3)
        return _judge(
            submitted, loss,
            "The covered calibration tank falls from 116 to 104 litres in three days.",
            f"The east calibration tank at Cinder Fen loses an average of {loss} litres "
            "per day during the covered trial.",
        )
    if key == "y64":
        waterline, sill = 914, 923 if revised else 903
        margin = waterline - sill
        direction = "above" if margin > 0 else "below"
        return _judge(
            submitted, margin,
            "In the independent spillway survey the waterline is at 914 mm and the west "
            f"sill is at {sill} mm above the survey datum.",
            f"The Cinder Fen test waterline stands {abs(margin)} mm {direction} the west spillway sill.",
            failure=(waterline - 903, "Cinder Fen spillway survey recheck failed. The amended "
                     "west sill elevation puts the crest above the test waterline.")
            if revised else None,
        )

    area = 3000 if key in ("k63", "a71") else 2000
    gain, rain, evaporation = (_whole(depth * area, 1000) for depth in (9, 14, 3))
    ticks, litres_per_tick = 700, 10
    pump = _whole(ticks * litres_per_tick, 1000)
    residual = gain - rain
    balance = "Only rain, evaporation, pumped export and net lateral exchange change storage."

    if key == "g23":
        return _judge(
            submitted, gain,
            "A stage rise of 9 mm over a fixed area of 2000 square metres converts to a storage gain.",
            f"Cinder Fen storm storage increases by {gain} cubic metres.",
        )
    if key == "b07":
        exchange = residual + evaporation
        return _judge(
            submitted, exchange,
            "Take storage change minus rainfall volume plus evaporation. "
            "The pump term is zero in this scenario.",
            "With the pump idle, Cinder Fen’s net lateral exchange during the storm "
            f"is −{-exchange} cubic metres.",
            {
                "pump": "The pump was idle throughout the budget interval.",
                "balance": "Only rain, evaporation and net lateral exchange change storage.",
            },
        )
    if key == "h33":
        return _judge(
            submitted, pump,
            "Multiply 700 register ticks by 10 litres and divide by 1000 litres per cubic metre.",
            f"The logged pump volume at Cinder Fen is {pump} cubic metres.",
            failure=(_whole(ticks * 100, 1000), "Cinder Fen pump conversion failed. "
                     "The submitted volume assigns 100 litres to each register tick. "
                     "The meter scale is 10 litres per tick."),
        )
    if key == "x52":
        return _judge(
            submitted, residual,
            "Subtract rainfall alone from the measured storage change. The stage rise is 9 mm "
            "and rainfall is 14 mm over 2000 square metres.",
            f"Cinder Fen’s storm storage change less rainfall is −{-residual} cubic metres "
            "before any loss adjustments.",
        )
    if key == "m94":
        exchange = residual + evaporation + pump
        return _judge(
            submitted, exchange,
            "Subtract rainfall volume from storage change, then add 6 cubic metres of evaporation "
            "and 7 cubic metres of pumped export.",
            "With the logged pump export, Cinder Fen’s net lateral exchange during the storm "
            f"is {exchange:+d} cubic metres.",
            {
                "pump": "All 700 register ticks represent water exported during this storm.",
                "balance": balance,
            },
        )
    if key == "p20":
        pulses = ((11, 600), (2, 700))
        export = _whole(sum(flow * duration for flow, duration in pulses), 1000)
        return _judge(
            submitted, export,
            "The two recorded outlet pulses are 11 litres per second for 600 seconds "
            "and 2 litres per second for 700 seconds.",
            f"The Cinder Fen outlet flume records {export} cubic metres of storm export in two pulses.",
        )
    if key == "d75":
        return _judge(
            submitted, rain,
            "Integrate 14 mm of storm rainfall over a fixed area of 2000 square metres.",
            f"Storm rainfall contributes {rain} cubic metres directly to Cinder Fen.",
        )
    if key == "k63":
        return _judge(
            submitted, gain,
            "A 9 mm stage rise covers 3000 square metres of fixed basin area.",
            f"Birch Fen storm storage increases by {gain} cubic metres.",
        )
    if key == "a71":
        exchange = residual + evaporation + 4
        return _judge(
            submitted, exchange,
            "Use a 9 mm stage rise, 14 mm of rain and 3 mm of evaporation over 3000 square metres, "
            "plus 4 cubic metres of pump export.",
            "With the logged pump export, Birch Fen’s net lateral exchange during the storm "
            f"is −{-exchange} cubic metres.",
            {
                "pump": "The full 4 cubic metres of pump export belong to this storm.",
                "balance": balance,
            },
        )
    return None


def _visits(directions, sites):
    position = 0
    hits = []
    for tick, direction in enumerate(directions, 1):
        position = (position + direction) % sites
        if position == 2:
            hits.append(tick)
    return hits


def _walks(key, submitted, revised):
    if key == "a03":
        original = (1, 1, -1, 1, 1, 1)
        directions = (1, 1, -1, -1, 1, 1) if revised else original
        hits = _visits(directions, 5)
        second = hits[1]
        word = "".join("+" if turn > 0 else "−" for turn in directions)
        time = {4: "four", 6: "six"}[second]
        return _judge(
            submitted, second,
            f"Read the separate replay from site 0 as {word} with clockwise positive. "
            f"The beacon is reached at ticks two and {time}.",
            f"On the five-site ring replay, the second beacon visit occurs at tick {time}.",
            failure=(_visits(original, 5)[1], "Five-site ring replay recheck failed. The fourth "
                     "turn was corrected to counterclockwise, changing the second beacon visit time.")
            if revised else None,
        )

    if key in ("d12", "e92", "k46", "p47", "w87", "n24", "h81"):
        sites = 5
    elif key in ("r63", "v84"):
        sites = 6
    elif key == "m66":
        sites = 8
    else:
        return None

    horizon = 6
    paths = [(word, _visits(word, sites)) for word in product((-1, 1), repeat=horizon)]
    visited = sum(bool(hits) for _, hits in paths)
    endpoints = sum(horizon in hits for _, hits in paths)
    first_arrivals = sum(hits == [horizon] for _, hits in paths)
    if key == "d12":
        return _judge(
            submitted, visited,
            "Enumerate all 64 clockwise or counterclockwise strings. Count a path once "
            "if any tick reaches site 2.",
            f"On the five-site ring, {visited} paths from site 0 visit the beacon by tick six.",
        )
    if key == "e92":
        mass = sum(2 ** word.count(1) for word, hits in paths if hits)
        return _judge(
            submitted, mass,
            "Weight each path hitting site 2 by two for each clockwise step and one for each "
            "counterclockwise step. Divide the total by 3 to the sixth power.",
            "For independent steps with a two-to-one clockwise bias on the five-site ring, "
            f"the chance of reaching the beacon by tick six from site 0 is {mass}/{3 ** horizon}.",
            {
                "law": "Steps are independent. Clockwise adds one modulo five and has probability "
                       "2/3. Counterclockwise subtracts one and has probability 1/3.",
            },
        )
    if key in ("k46", "n24"):
        return _judge(
            submitted, first_arrivals,
            "Require the first five positions to avoid site 2 and the sixth to equal it modulo five.",
            f"On the five-site ring, {first_arrivals} paths from site 0 make their first beacon "
            "visit at tick six.",
            failure=(endpoints, "Five-site ring first arrival check failed. Counting all beacon "
                     "endpoints at tick six includes paths that already visited site 2 earlier."),
        )
    if key == "p47":
        return _judge(
            submitted, endpoints,
            "Count six-step strings ending at site 2 modulo five, including those that visited earlier.",
            f"On the five-site ring, {endpoints} paths from site 0 end at the beacon at tick six.",
        )
    if key == "w87":
        repeat = sum(len(hits) >= 2 for _, hits in paths)
        return _judge(
            submitted, repeat,
            "Tally every visit to site 2 in each six-step path. Keep paths with two or more visits.",
            f"On the five-site ring, {repeat} paths from site 0 visit the beacon at least twice "
            "by tick six.",
        )
    if key == "h81":
        twice = sum(len(hits) == 2 for _, hits in paths)
        return _judge(
            submitted, twice,
            "Count paths with exactly two occurrences of site 2 among the six successive positions.",
            f"On the five-site ring, {twice} paths from site 0 visit the beacon exactly twice "
            "by tick six.",
        )
    if key == "r63":
        return _judge(
            submitted, endpoints,
            "Count strings whose final displacement is congruent to 2 modulo six.",
            f"On the six-site ring, {endpoints} paths from site 0 end at the beacon at tick six.",
        )
    if key == "v84":
        return _judge(
            submitted, visited,
            "Test all six positions of each path for at least one visit to site 2 modulo six.",
            f"On the six-site ring, {visited} paths from site 0 visit the beacon by tick six.",
        )
    return _judge(
        submitted, endpoints,
        "End displacements of 2 and −6 both reach site 2 modulo eight.",
        f"On the eight-site test ring, {endpoints} paths from site 0 end at the beacon at tick six.",
    )


def _polishing(key, submitted, revised):
    if key == "k91":
        gap = abs(311 - 316)
        return _judge(
            submitted, gap,
            "Two duplicate camera readings are 311 and 316 micrometres.",
            f"The duplicate Arcadia inspection camera readings on the calibration plate differ "
            f"by {gap} micrometres.",
        )
    if key == "i36":
        roughness = (8, 9, 10, 11, 12, 12, 13, 15)
        inclusive = sum(x <= 12 for x in roughness)
        count = sum(x < 12 for x in roughness) if revised else inclusive
        return _judge(
            submitted, count,
            "In the independent strip audit, four of eight roughness readings are below 12 nm."
            if revised else
            "In the independent strip audit, six of eight roughness readings are at most 12 nm.",
            f"In Arcadia’s separate roughness audit, {count} strips meet the "
            + ("strict" if revised else "inclusive") + " 12 nm limit.",
            failure=(inclusive, "Arcadia roughness audit recheck failed. The revised rule "
                     "requires strictly below 12 nm, excluding the two strips on the boundary.")
            if revised else None,
        )
    if key == "b58":
        extra = 33 - 32
        return _judge(
            submitted, extra,
            "Subtract 32 lenses accepted on the old line from 33 on the new line.",
            f"At Bayview the new polishing line produced {extra} more accepted lens than "
            "the old line in the trial.",
        )
    if key == "g31":
        change = _whole(10000 * (Fraction(33, 50) - Fraction(32, 40)))
        return _judge(
            submitted, change,
            "Compare 33 accepted out of 50 new-line lenses with 32 out of 40 old-line lenses.",
            f"Bayview’s pooled acceptance difference is −{-change} basis points for the new "
            "polishing line relative to the old.",
        )

    # Each pair is (accepted, inspected). Grade order is standard, then hard.
    new = ((9, 10), (36, 90))
    old = ((64, 80), (7, 20))

    def pooled_rate(line):
        return Fraction(sum(passed for passed, _ in line), sum(size for _, size in line))

    pooled = _whole(10000 * (pooled_rate(new) - pooled_rate(old)))
    standard, hard = (
        _whole(10000 * (Fraction(*a) - Fraction(*b))) for a, b in zip(new, old)
    )
    if key == "n95":
        return _judge(
            submitted, pooled,
            "The new line passed 45 of 100 lenses and the old line passed 71 of 100. "
            "Subtract old from new.",
            f"Arcadia’s pooled acceptance difference is −{-pooled} basis points for the new "
            "polishing line relative to the old.",
        )
    if key == "u31":
        return _judge(
            submitted, standard,
            "For standard glass compare 9 of 10 accepted on the new line with 64 of 80 on the old.",
            "On Arcadia standard glass the new polishing line’s acceptance rate exceeds the "
            f"old line’s by {standard} basis points.",
        )
    if key == "l51":
        return _judge(
            submitted, hard,
            "For hard glass compare 36 of 90 accepted on the new line with 7 of 20 on the old.",
            "On Arcadia hard glass the new polishing line’s acceptance rate exceeds the old "
            f"line’s by {hard} basis points.",
        )

    if key == "v62":
        standard_share = 80
        label = "four-to-one mix of standard to hard glass"
        detail = "Weight the two within-grade differences by 4/5 for standard glass and 1/5 for hard glass."
    elif key == "f18":
        standard_share = 10
        label = "one-to-nine mix of standard to hard glass"
        detail = "Weight the two within-grade differences by 1/10 for standard glass and 9/10 for hard glass."
    elif key in ("a45", "j54"):
        standard_share = 50
        label = "equal mix of standard and hard glass"
        detail = "Give the standard and hard glass acceptance differences equal weight."
    else:
        return None
    hard_share = 100 - standard_share
    change = _whole(standard * standard_share + hard * hard_share, 100)
    return _judge(
        submitted, change, detail,
        f"At a common {label}, Arcadia’s projected acceptance advantage for the new "
        f"polishing line is {change} basis points.",
        {
            "mix": f"Both lines process {standard_share}% standard glass and {hard_share}% hard glass.",
            "rates": "Each line retains its observed acceptance rate within each grade.",
        },
        failure=(pooled, "Arcadia equal-mix check failed. Pooling the two grades leaves "
                 "different standard glass shares on the new and old polishing lines, 10% and "
                 "80% respectively.") if standard_share == 50 else None,
    )


def verdict(attempt_id, certificate, revised=False) -> dict:
    """Check one scoped integer. Revision changes only the named local measurement."""
    if type(attempt_id) is not str or type(revised) is not bool:
        return _reject("Use a registered text identifier and a Boolean revision flag.")
    if type(certificate) is not int:
        return _reject("This certificate requires an exact JSON integer in the specified units.")
    for evaluate in (_photometry, _hydrology, _walks, _polishing):
        assessment = evaluate(attempt_id, certificate, revised)
        if assessment is not None:
            return assessment
    return _reject("No local measurement is registered for this identifier.")
