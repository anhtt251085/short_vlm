"""Data contracts for projects and briefs."""

from __future__ import annotations

from typing import Literal

from .actors import ACTIONS, COLOURS, FEELINGS, LOOKS, OUTFITS
from .cast import CAST
from .illustrate import POSES
from .world import OBJECTS, PLACES

from pydantic import BaseModel, Field, field_validator, model_validator


class ProjectIn(BaseModel):
    product_name: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=2000)
    language: Literal["vi", "en"] = "vi"
    target_seconds: int = Field(default=20, ge=5, le=60)
    tone: str = Field(default="friendly", max_length=40)
    use_voice: bool = True


def _one_of(value, known, otherwise):
    return value if value in known else otherwise


class Role(BaseModel):
    """Somebody in the story. They look the same in every scene."""
    name: str = Field(min_length=1, max_length=40)
    look: str = "man"
    outfit: str = "casual"
    colour: str = "blue"

    @model_validator(mode="after")
    def _known(self) -> "Role":
        self.look, self.outfit, self.colour = _one_of(self.look, LOOKS, "man"), _one_of(self.outfit, OUTFITS, "casual"), _one_of(self.colour, COLOURS, "blue")
        return self


class Act(BaseModel):
    """What one person does in one scene."""
    who: str = Field(max_length=40)
    action: str = "stand"
    feeling: str = "neutral"
    holds: str = ""     # one of world.OBJECTS, in the hands or on the table
    wears: str = ""     # other clothes than usual in this scene, one of actors.OUTFITS
    colour: str = ""    # and their colour, one of actors.COLOURS

    @model_validator(mode="after")
    def _known(self) -> "Act":
        self.action, self.feeling, self.holds = _one_of(self.action, ACTIONS, "stand"), _one_of(self.feeling, FEELINGS, "neutral"), _one_of(self.holds, OBJECTS, "")
        self.wears, self.colour = _one_of(self.wears, OUTFITS, ""), _one_of(self.colour, COLOURS, "")
        return self


class Visual(BaseModel):
    pose: str = "idle"  # one of illustrate.POSES
    prop: str = "none"  # one of world.OBJECTS, "none", or "auto": things appear as they are mentioned
    place: str = ""     # one of world.PLACES; empty: follows the words
    time: Literal["", "day", "night"] = ""
    actors: list[Act] = Field(default_factory=list, max_length=3)   # empty: the presenter is on screen
    then: list[Act] = Field(default_factory=list, max_length=3)     # what changes halfway through the scene; empty: nothing

    def sanitized(self) -> "Visual":
        return Visual(
            pose=self.pose if self.pose in POSES else "idle",
            prop=self.prop if self.prop in OBJECTS or self.prop == "auto" else "none",
            place=self.place if self.place in PLACES else "", time=self.time, actors=self.actors, then=self.then,
        )


class Beat(BaseModel):
    on_screen: str = Field(min_length=1, max_length=120)
    voiceover: str = Field(default="", max_length=400)
    visual: Visual = Field(default_factory=Visual)


class Brief(BaseModel):
    story: str = Field(default="problem_idea_action_result", max_length=60)
    hook: str = Field(min_length=1, max_length=200)
    cast: list[Role] = Field(default_factory=list, max_length=6)    # the people in the story
    beats: list[Beat] = Field(min_length=1, max_length=12)
    cta: str = Field(min_length=1, max_length=120)
    caption: str = Field(default="", max_length=2200)
    hashtags: list[str] = Field(default_factory=list, max_length=15)
    background: str = Field(default="#1f2a44", pattern=r"^#[0-9a-fA-F]{6}$")
    accent: str = Field(default="#ffb703", pattern=r"^#[0-9a-fA-F]{6}$")
    ai_disclosure: bool = True
    character: bool = True
    presenter: str = "fox"  # someone from cast.py speaks the script; simple: flat drawn character
    outfit: str = ""        # empty: the usual clothes
    claims_flags: list[str] = Field(default_factory=list)

    @field_validator("presenter")
    @classmethod
    def _known(cls, v: str) -> str:
        if v != "simple" and v not in CAST:
            raise ValueError(f"unknown character: {v}")
        return v

    @model_validator(mode="after")
    def _outfit(self) -> "Brief":
        if self.outfit and (self.presenter == "simple" or self.outfit not in CAST[self.presenter].outfits):
            raise ValueError(f"{self.presenter} has no outfit called {self.outfit}")
        return self


class Project(BaseModel):
    id: str
    input: ProjectIn
    brief: Brief | None = None
    brief_source: Literal["llm", "template", "user"] | None = None
    image: str | None = None
    video: str | None = None
    qa: list[dict] | None = None
    created_at: str


# ------------------------------------------------------------------ the factory

Status = Literal["writing", "script", "queued", "rendering", "checking", "review", "approved", "rejected", "failed"]
Platform = Literal["youtube", "tiktok"]


class EpisodeIn(BaseModel):
    """What a person or an AI agent hands in."""
    story: str = Field(min_length=10, max_length=4000)
    context: str = Field(default="", max_length=6000)
    sources: list[str] = Field(default_factory=list, max_length=20)
    title: str = Field(default="", max_length=100)
    character: str = "auto"                     # auto: chosen from the story
    outfit: str = "auto"                        # auto: chosen from the story; empty: the usual clothes
    language: Literal["vi", "en"] = "vi"
    target_seconds: int = Field(default=30, ge=10, le=60)
    use_voice: bool = True
    check_script_first: bool = False            # stop after writing, so someone can read the script before it is filmed
    reviewer: Literal["human", "ai"] = "human"  # who may approve the finished video
    sponsored: bool = False                     # paid partnership or gifted product
    created_by: str = Field(default="person", max_length=60)

    @model_validator(mode="after")
    def _known(self) -> "EpisodeIn":
        if self.character != "auto" and self.character not in CAST:
            raise ValueError(f"unknown character: {self.character}")
        if self.outfit not in ("auto", "") and (self.character == "auto" or self.outfit not in CAST[self.character].outfits):
            raise ValueError(f"unknown outfit: {self.outfit}")
        return self


class Check(BaseModel):
    name: str
    ok: bool
    level: Literal["must", "look"] = "must"     # must: stops approval by AI; look: a person should look at it
    detail: str = ""
    fix: str = ""                               # what the writer should change, if a new script can solve it


class Post(BaseModel):
    platform: Platform
    privacy: Literal["private", "unlisted", "public"] = "private"
    at: str | None = None                       # when to post (UTC); empty: as soon as possible
    status: Literal["waiting", "sending", "processing", "in_inbox", "posted", "failed", "unknown"] = "waiting"
    remote_id: str = ""
    url: str = ""
    error: str = ""


class Episode(EpisodeIn):
    id: str
    status: Status = "writing"
    brief: Brief | None = None
    brief_source: Literal["llm", "template", "user"] | None = None
    fixes: int = 0                                         # how often the AI has corrected its own video
    verify: list[str] = Field(default_factory=list)       # statements the writer wants someone to check
    checks: list[Check] = Field(default_factory=list)
    has_video: bool = False
    has_voice: bool = False
    seconds: float = 0
    reviewed_by: str = ""
    review_note: str = ""
    posts: list[Post] = Field(default_factory=list)
    error: str = ""
    log: list[dict] = Field(default_factory=list)
    created_at: str = ""
    updated_at: str = ""
