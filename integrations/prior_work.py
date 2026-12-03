"""Source-bound evidence available before model inference."""
from integrations.three_cubes import target

PAPER = "https://arxiv.org/abs/2007.01209"
KNOWN = [-80538738812075974, 80435758145817515, 12602123297335631]

def cube_evidence(goal):
    n = target(goal)
    if n is None:
        return {}
    source = {"url": PAPER, "text": "Booker and Sutherland, On a question of Mordell (2020). Use an array of three signed integers as the certificate."}
    config = {"sources": [source]}
    if n == 42:
        source.update(status="published resolution", checked_on="2026-12-03")
        config["established"] = {
            "strategy":"Recheck the published witness using integer arithmetic.",
            "claim":"The three cited integers have cubes summing to 42.",
            "certificate":KNOWN, "sources":[PAPER],
            "next_action":"Record established resolution after independent exact verification."}
    return config
