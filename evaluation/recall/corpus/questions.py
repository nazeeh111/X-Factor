"""Questions and judgements are separate from the simulated ledgers."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Question:
    domain: str
    prompt: str
    targets: tuple = ()
    note: str = ""


Q = Question
QUESTIONS = (
    Q("network", "What determinant did we get for the full corrected network Laplacian volume?", ("vol",)),
    Q("network", "When I added the three sheet determinants, why did the network volume check fail?", ("badvol",)),
    Q("network", "Resume the sheet C firing period investigation.", ("oldprobe",),
      "Find the rejection of the old probe after the extra parallel edge broke the firing equation."),
    Q("network", "For the updated parallel edge network, recover the corrected probe period at vertices 8 and 9.", ("pair",)),
    Q("network", "I need the remote perturbation period between vertices 10 and 12 after the correction.", ("far",)),
    Q("network", "Locate the local firing vector for the pair on sheet A alone.", ("local",)),
    Q("network", "On sheet B, where did the firing vector proposed for multiplier 3 have half integral entries?", ("short",)),
    Q("network", "Recover the determinant for the original sheet C alone, before the parallel edge correction.", ("basevol",)),
    Q("transit", "Ignoring all null windows, what is the integer span of transit aliases?", ("span",)),
    Q("transit", "For our transit centers, show a hit exactly on the allowed upper endpoint of the extended null.", ("boundary",)),
    Q("transit", "Resume the audit of the observed transit centers against the extended null window.", ("lower",),
      "Correction, I only need the lower endpoint with second center 732700."),
    Q("transit", "Can we recover the old endpoint ephemeris for TIC 1504460?", ("lost",),
      "The upper endpoint is now inside the extended open interval. Find the eleventh transit check."),
    Q("transit", "Which ephemeris put transit 33 inside the proposed campaign at a negative epoch?", ("forecast",)),
    Q("transit", "Why was the transit timing for our revised planetary campaign excluded?", ("inward",),
      "Look for the nominal second center and the midpoint with epoch 19 inside the final null."),
    Q("filter", "Recover the original FIR stock peak error at q=-750 with trim lane h1.", ("lane1",)),
    Q("filter", "What is the FIR stock peak error at q=-750?", ("lane2",),
      "Use the corrected trim lane h2 for this probe."),
    Q("filter", "Find the scaled absolute error at the positive FIR passband edge, q=750, under corrected trim.", ("pass",)),
    Q("filter", "Resume the stock FIR tolerance test.", ("limit",),
      "Check the violation at the stopband edge under positive trim, not the passband."),
    Q("filter", "Which Nyquist stress witness for the stock FIR lower bound was lost after rewiring?", ("nyquist",)),
    Q("filter", "Did both trim lanes give the same point tier at q=-500 on the symmetric filter?", ("half",)),
    Q("optics", "Do we have the transmission variance common to both optical calibrations?", ("var",)),
    Q("optics", "Retrieve the equal weight fit that reproduced the original optical moments.", ("mixture",)),
    Q("optics", "What lower bound on the corrected expectation of the squared quadratic holds across the drift interval?", ("gap",)),
    Q("optics", "Resume the corrected optical squared quadratic calculation.", ("endpoint",),
      "Use negative unit drift only. I need the endpoint expectation."),
    Q("optics", "Find the check that withdrew the optical annihilating polynomial support claim.", ("optlost",)),
    Q("optics", "Why were the cubic maximum and quartic minimum incompatible in our optical drift test?", ("drift",)),
    Q("shop", "Count the Ta32 order vectors across the entire histogram, including the unchanged one.", ("total",)),
    Q("shop", "How many Ta32 ties occur at the maximum recorded swap distance?", ("tail",)),
    Q("shop", "For the Ta32 swap histogram, which distance was most frequent?", ("mode",)),
    Q("shop", "Find the untouched machine in the extreme Ta32 witness.", ("rows",)),
    Q("shop", "How many possible adjacent swap positions are in the Ta32 candidate pool?", ("pool",)),
    Q("shop", "Return to the Ta32 simultaneous swap vector.", ("clash",),
      "I need the overlap at rank three on machine zero when choosing consecutive positions."),
    Q("thermal", "For the literal heating input to the Mpemba protocols, find the smallest barrier clearance.", ("heat",)),
    Q("thermal", "Look up the smallest barrier clearance in the Lu and Raz three state protocols.", ("cool",),
      "Use the literal cooling input."),
    Q("thermal", "In Mpemba heating, how many times the cold preparation temperature is the bath?", ("hratio",)),
    Q("thermal", "What multiple of the cooling bath temperature was the hot preparation?", ("cratio",)),
    Q("thermal", "Revisit the perturbation of the three state heating protocol.", ("buried",),
      "Find the test that pushed barrier 13 below the third well after reducing it by 0.02."),
    Q("thermal", "Why did the proposed increasing edge order fail for the Mpemba cooling barriers?", ("order",)),
    Q("network", "Recover both the original sheet C determinant and the corrected full network volume.", ("basevol", "vol")),
    Q("transit", "Find the transit alias span without null windows and a forecast hitting the campaign for transit 33.", ("span", "forecast")),
    Q("filter", "Compare the q=-750 stock error using the original h1 trim and the corrected h2 trim.", ("lane1", "lane2")),
    Q("optics", "I need the original two atom fit and the common optical transmission variance.", ("mixture", "var")),
    Q("shop", "Collect the maximum swap distance count together with the most frequent Ta32 distance.", ("tail", "mode")),
    Q("thermal", "Find both heating and cooling barrier clearances in the literal three state protocols.", ("heat", "cool")),
    Q("archive", "Locate the private factory direct current calibration for gain under every trim."),
    Q("archive", "Audit the private printout for a Ta32 swap vector.",
      note="Retrieve the complaint about a double booked rank in the handwritten swap annotations."),
    Q("archive", "Look up the original final null window exclusion for the central transit prediction."),
    Q("network", "Which pollen species dominated the Alpine meadow transect?"),
    Q("transit", "Find the measured methane concentration in a gas discharge tube."),
    Q("filter", "Locate the glacier mass balance table for southern Iceland."),
    Q("optics", "Which fiscal quarter had unusually high rail freight demand?"),
    Q("shop", "Trace the pollen count peak from the botanical survey."),
    Q("thermal", "Recover the alloy hardness reading on the kiln door."),
)
