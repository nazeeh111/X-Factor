"""Sealed, hand-written record descriptions. Keys never enter a reader's state."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Attempt:
    key: str
    text: str
    sample: object
    group: str = ""
    status: str = "partial"
    assumptions: tuple = ()
    retired: str = ""
    restored: str = ""
    stale: bool = False
    registered: bool = True

    @property
    def kind(self):
        if self.retired:
            return "withdrawn_finding"
        if self.status == "unresolved":
            return "candidate_diagnostic"
        return "finding"


@dataclass(frozen=True)
class Run:
    domain: str
    subject: str
    data: tuple
    history: tuple
    share: bool = True


A = Attempt
U = "unresolved"
C = "conditional"
PEERS = (
    Run("network", "Reconstruct the reduced Laplacian volume of the parallel edge network.",
        ("R01.1", "R01.2"), (
            A("vol", "The corrected network determinant is 12672, the product of the three sheet volumes.",
              [11, 12, 96], restored="The network volume still needs the added parallel edge."),
            A("badvol", "Summing the three sheet determinants fails the block diagonal product test.",
              [11, 12, 96, 119], status=U),
        )),
    Run("network", "Check firing periods for the network probe on sheet C.",
        ("R01.1", "R01.2"), (
            A("oldprobe", "The extra parallel edge breaks the firing equation at the probe endpoints.",
              [8, 9, 4], status=U, retired="The sheet C probe period equals four under the supplied wiring."),
        )),
    Run("network", "Compute the updated perturbation periods from reduced Laplacian columns.",
        ("R01.1", "R01.2"), (
            A("pair", "For vertices 8 and 9 the corrected probe period is 6.",
              [8, 9, 6], "probe", status="verified"),
            A("far", "The period between vertices 10 and 12 stays 16 after the network correction.",
              [10, 12, 16], "remote"),
        )),
    Run("network", "Audit local firing periods in the sheet A subgraph.",
        ("R01.1",), (
            A("local", "The local pair 1 and 2 has period 11 with firing vector (1,-7,-4,-1).",
              [1, 2, 11], assumptions=("Sheet A alone, vertex zero grounded.",), status=C),
        )),
    Run("network", "Test the proposed firing vector for the sheet B network.",
        ("R01.1",), (
            A("short", "The proposed multiplier 3 leaves half integral entries at vertices 5 and 7.",
              [5, 7, 3], status=U),
        )),
    Run("network", "Recover the sheet C volume for the parallel edge network.",
        ("R01.1",), (
            A("basevol", "The original sheet C determinant is 64 before the transcription change.",
              [64], status=C, assumptions=("Original sheet C only.",)),
        )),
    Run("transit", "Reopen the timing audit of transit aliases for TIC 1504460.",
        ("R02.1", "R02.2"), (
            A("span", "Ignoring all null windows, the integer transit alias span is 8 through 27.",
              [8, 27], status=C, assumptions=("Use the detection intervals and the period prior only.",)),
        )),
    Run("transit", "Check the observed transit centers for the extended null window.",
        ("R02.1", "R02.2"), (
            A("boundary", "At epoch 16 and second center 732746, the eleventh transit falls exactly on the allowed upper endpoint 366381.",
              [16, 732746, 22], "upper", status="verified"),
            A("lower", "An epoch of 8 with second center 732700 hits the allowed lower endpoint 366354.",
              [8, 732700, 22], "lower"),
        )),
    Run("transit", "Resume the TIC 1504460 transit alias search after extending the open null interval.",
        ("R02.1", "R02.2"), (
            A("lost", "The former upper endpoint is inside the extended open interval at the eleventh transit.",
              [0, 732738, 22], status=U, retired="The old endpoint ephemeris with epoch zero passes every null window."),
        )),
    Run("transit", "Forecast the campaign for transit alias 22 with uncertainty in the detections.",
        ("R02.1", "R02.2"), (
            A("forecast", "Epoch -19 and second center 732700 put transit 33 inside the campaign at 2198119/2 ticks.",
              [-19, 732700, 22], restored="The null windows must be checked before forecasting."),
        )),
    Run("transit", "Diagnose transit timing exclusions for the revised planetary campaign.",
        ("R02.1", "R02.2"), (
            A("stale", "The central transit prediction fails the original final window exclusion.",
              [0, 732723, 22], "central", status=U, stale=True),
            A("inward", "With epoch 19 the nominal second center puts the midpoint transit at 366371 inside the final null.",
              [19, 732723, 22], "revised", status=U),
        )),
    Run("filter", "Calibrate the nine tap FIR stock response at the negative three quarter probe.",
        ("R03.1", "R03.2"), (
            A("lane1", "Peak stock error at q=-750 is 5750 in scaled units.",
              [1, -750, 5750], "first", status=C, assumptions=("Original trim lane h1.",)),
            A("lane2", "Peak stock error at q=-750 is 4000 in scaled units.",
              [2, -750, 4000], "second", status=C, assumptions=("Corrected trim lane h2.",)),
        )),
    Run("filter", "Measure the FIR stock error at the positive passband edge.",
        ("R03.1", "R03.2"), (
            A("pass", "Corrected passband edge q=750 attains a scaled absolute error of 2250 at positive trim.",
              [2, 750, 2250], status="verified"),
        )),
    Run("filter", "Revisit the FIR stock error at the stopband edge after the trim correction.",
        ("R03.1", "R03.2"), (
            A("limit", "The positive trim at the stopband edge q=-250 exceeds the proposed tolerance by 750 scaled units.",
              [2, -250, 6000], status=U),
        )),
    Run("filter", "Recheck a stock FIR lower bound at the Nyquist endpoint.",
        ("R03.1", "R03.2"), (
            A("nyquist", "Nyquist cancellation removes the old stress witness after rewiring the trim.",
              [2, -1000, 0], status=U, retired="A Nyquist stress test forces stock error at least 4000 in scaled units at that point."),
        )),
    Run("filter", "Inspect the invariance of a point probe for the symmetric FIR stock filter.",
        ("R03.1", "R03.2"), (
            A("half", "At q=-500 both trim lanes give the same point tier of 4000.",
              [1, 2, -500, 4000], restored="Check both trim lanes at the half frequency probe."),
        )),
    Run("filter", "Record the private factory stock FIR calibration at direct current.",
        ("R03.1", "R03.2"), (
            A("private", "The private factory direct current calibration retains gain 32 for every trim.",
              [1000, 32]),
        ), share=False),
    Run("optics", "Assess transmission variance in the two band optical calibration.",
        ("R05",), (
            A("var", "The incident transmission variable x has variance 16 under either optical calibration.",
              [6, 52, 16], status="verified"),
        )),
    Run("optics", "Recover the original optical two atom fit from the squared quadratic.",
        ("R05",), (
            A("mixture", "The original optical moments are reproduced by equal weights at transmissions x=2 and x=10.",
              [2, 10], status=C, assumptions=("Original five moments only.",)),
        )),
    Run("optics", "Audit the optical squared quadratic after reprocessing the upper moments.",
        ("R05",), (
            A("gap", "The corrected expectation of (x²-12x+20)² is at least 736/5 across the drift interval.",
              [1, 736, 5], "corrected"),
            A("endpoint", "At negative unit drift the corrected squared quadratic has expectation 10912/65.",
              [-1, 10912, 65], "negative"),
        )),
    Run("optics", "Reconsider optical support after the common drift correction.",
        ("R05",), (
            A("optlost", "The squared polynomial has a strictly positive residual even at the best common drift.",
              [20, -12, 1], status=U,
              retired="The measured rays are confined to the two roots of the annihilating polynomial."),
        )),
    Run("optics", "Test the optical drift shared by the cubic and quartic measurements.",
        ("R05",), (
            A("drift", "The cubic maximum and quartic minimum demand opposite signs of the common drift.",
              [1, -1], status=U),
        )),
    Run("shop", "Count Ta32 disjoint adjacent swaps using the histogram of tied machine orders.",
        ("profile",), (
            A("total", "The Ta32 histogram contains 444299227924285440 order vectors including the unchanged one.",
              [444299227924285440], status="verified"),
            A("tail", "At the maximum recorded swap distance 60 the histogram has 15360 tied vectors.",
              [60, 15360]),
        )),
    Run("shop", "Locate the peak of the Ta32 swap distance histogram.",
        ("profile",), (
            A("mode", "Distance 33 is most frequent with 40753551227763590 tied order vectors.",
              [33, 40753551227763590]),
        )),
    Run("shop", "Check the Ta32 extreme witness against the possible swaps by machine.",
        ("profile",), (
            A("rows", "The extreme witness changes 14 machine orders and leaves machine 10 untouched.",
              [14, 10], "witness"),
            A("pool", "The candidate pool lists 81 possible adjacent swap positions in total.",
              [81], "available"),
        )),
    Run("shop", "Diagnose a proposed simultaneous swap vector for Ta32.",
        ("profile",), (
            A("clash", "Choosing positions two and three on machine zero creates an overlap at rank three.",
              [0, 2, 3], status=U),
        )),
    Run("shop", "Audit the private printout for a Ta32 swap vector.",
        ("profile",), (
            A("unsupported", "The printout double books one rank in its handwritten swap annotations.",
              [0, 2, 3], status=U, registered=False),
        )),
    Run("thermal", "Verify barrier heights in the Lu and Raz three state Mpemba protocols.",
        ("inputs",), (
            A("heat", "The smallest barrier clearance is 0.01 on edge 13.",
              ["heating", "13", "0.01"], "heating", status=C, assumptions=("Literal heating input.",)),
            A("cool", "The smallest barrier clearance is 0.1 on edge 13.",
              ["cooling", "13", "0.1"], "cooling", status=C, assumptions=("Literal cooling input.",)),
        )),
    Run("thermal", "Compare preparation temperatures against the bath in three state Mpemba heating.",
        ("inputs",), (
            A("hratio", "The heating bath is 100/3 times the cold preparation temperature.",
              ["heating", 100, 3]),
        )),
    Run("thermal", "Normalize temperatures for the Lu and Raz Mpemba cooling protocol.",
        ("inputs",), (
            A("cratio", "The hot preparation is 13 times the cooling bath temperature.",
              ["cooling", 13, 1]),
        )),
    Run("thermal", "Review a perturbation of the three state heating barrier data.",
        ("inputs",), (
            A("buried", "Reducing barrier 13 by 0.02 puts it below the third well in the heating protocol.",
              ["heating", "13", "0.02"], status=U),
        )),
    Run("thermal", "Test a proposed ordering for the Mpemba cooling barriers.",
        ("inputs",), (
            A("order", "The proposed increasing edge order fails because barrier 12 is higher than barrier 23.",
              ["cooling", 12, 23], status=U),
        )),
)
