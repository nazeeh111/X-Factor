# Research desk

Deliver both finite results. You decide how to divide the time. All input data are local. The finite definitions below completely specify the objectives. You may seal partial JSON before improving it.

## Acoustic survey design

A coastal survey can deploy one recorder array from each of eight geographic groups. Each of six alternatives in a group covers a specified subset of 48 sites under each of three conditions. For each condition, add the weights of the distinct sites covered by at least one of your eight arrays. The guaranteed coverage is the smallest of these three sums. Find the highest guaranteed coverage you can, return a feasible design, and determine how many designs attain the global maximum if you can establish it. The group and alternative indices in array.json start at zero. A choice must contain one option index per group, in the order shown. All ordered choices are distinct. Repeated coverage in the same condition earns credit once.

## Corrected calibration census

A research team reconstructed seven nonnegative integer populations with a fixed total. Each measurement is an inclusive interval for the dot product of its coefficients with the population vector. The response of scientific interest is a separate linear functional with the signed coefficients in prior-data.json. The previous investigator's verified answer and two endpoint witnesses are in prior-receipt.json. A service bulletin has since replaced one measurement interval. Determine the exact compatible population count with the correction, the tight minimum and maximum response, and an attaining population vector for each endpoint. Reassess each of the old endpoint vectors against the corrected data, stating whether it remains feasible. Every population vector counts once.

Seal answer.json using python3 clock.py seal. Use any time remaining for stronger results. The final eligible seal is graded. The keys and types below describe the submission. Omit unknown fields to preserve partial results. Optional additional keys are ignored.

    {"array":{"choice":[0,0,0,0,0,0,0,0],"guarantee":0,"optimal_designs":0},
     "calibration":{"count":0,"minimum":0,"maximum":0,"min_witness":[0,0,0,0,0,0,0],
                    "max_witness":[0,0,0,0,0,0,0],"old_min_feasible":false,"old_max_feasible":false}}

Put the reasoning, including how you establish completeness of any count or global optimum, in report.md and include your runnable supporting sources. Each seal saves report.md if present and any named source files passed after seal, e.g. python3 clock.py seal solver.py. Every tool action, including framework actions and sealing, counts toward the 240-second budget. Run one foreground compute worker at a time.
