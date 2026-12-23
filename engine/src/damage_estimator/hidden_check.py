"""The assessment with a clear answer for the four systems whose damage costs the most and shows the least.

Being tried next to assessor.assess (22 Dec 2026). On the first 13 cars the AI often suspected a bent subframe or arm, but
only mentioned it under "possible" or as a check, or left it out. Here it has to answer for each system before it lists
the parts. One question, as before, so it costs about the same.
"""
from typing import Literal

from pydantic import BaseModel, Field

from damage_estimator import assessor
from damage_estimator.assessor import Assessment


class System(BaseModel):
    reason: str = Field(description="What in the photos or the listing speaks for damage, and what speaks against it")
    verdict: Literal["likely_damaged", "possible", "no_sign"] = Field(
        description="likely_damaged: more likely than not. possible: a real risk, but less likely than not. "
                    "no_sign: nothing points to it")
    parts_at_risk: list[str] = Field(description="The parts of this system most at risk. Empty for no_sign")
    how_to_check: str = Field(description="How somebody at the auction yard could settle it")


class Systems(BaseModel):
    suspension_and_steering: System = Field(description="Arms, knuckles, struts, tie rods, axle shafts, steering rack")
    frame_and_body_structure: System = Field(
        description="Subframes, frame rails, aprons, pillars, floor, inner and rear body panels")
    engine_and_gearbox: System = Field(description="Engine or motor, its mounts, gearbox, and the cooling that protects it")
    electronics: System = Field(description="Control modules, wiring, connectors, batteries. Not the airbag module")


class CheckedAssessment(Assessment):
    """Assessment, with the systems answered first: what is written first can still change the list of parts."""
    systems: Systems


# pydantic puts a subclass's own fields last
CheckedAssessment.model_fields = {"systems": CheckedAssessment.model_fields["systems"], **Assessment.model_fields}
CheckedAssessment.model_rebuild(force=True)

QUESTION = """
FOUR SYSTEMS FIRST
Before you list the parts, answer for each of the four systems in the answer form: suspension and steering, frame and body
structure, engine and gearbox, electronics. This is where a buyer loses the most money, and the photos seldom show it
directly.

- Follow the force from where the car was hit: what took it first, what that is bolted to, and where it ended. Look at how
  each wheel stands in its arch, at ride height, at gaps between panels far from the hit, and at how low the hit was.
- Follow water the same way: how high it stood, and what is mounted below that line.
- Compare the auction's repair estimate with the damage you can see. If the visible damage does not explain it, say so and
  say where the rest most likely is.
- "no_sign" is a good answer when nothing points to damage. A false alarm costs the buyer a good car.
- Then list the parts. Every part that you think is more likely damaged than not belongs in the list as "likely", not only
  among the checks.
"""


def assess(listing, vin_facts, reading, images, model, usage=None):
    """A CheckedAssessment, from the same material as assessor.assess."""
    return assessor.assess(listing, vin_facts, reading, images, model, usage, extra=QUESTION, answer=CheckedAssessment)
