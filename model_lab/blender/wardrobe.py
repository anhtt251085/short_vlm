"""Otto's costumes for the episodes, put on when an episode loads, so otto.blend does not grow with every new one.

Boss, courier, banker and cat are inside otto.blend (see trio.disguise). Every other costume is a function here.
"""

import math

import bpy
import numpy as np

import rig
import trio
from stage import ball, box, cyl, plate, tube  # noqa: F401
from trio import put, ring_path

HEAD = trio.otto_head(trio.LOOKS["otto"][rig.LOOK["otto"]]["bulb"])
DARK = "#1B1B22"


def front(x, z):
    return float(trio.on_front(HEAD, x, z))


def collar(root, colour="#FFFFFF", r=.030):
    put(tube(ring_path(HEAD, (0, .16), .515, off=.012), r, colour, "fabric", closed=True), root)


def doctor(root, body):
    """White collar and lapels, a head mirror, and the ear pieces of a stethoscope (the rest is held, see bits.cable)."""
    collar(root, "#F7FAFC", .034)
    for s in (-1, 1):
        y = body(s * .07, .44) - .022
        put(plate([(s * q, z) for q, z in ((.006, .02), (.135, .035), (.150, -.075), (.060, -.150), (.012, -.07))], .016, "#F7FAFC", "fabric", (0, y, .470), (14, 0, 0), r=.006), root, "body")
    q = ring_path(HEAD, (0, .10), .905, off=.006)
    put(tube(q, .016, "#2A3550", "leather", closed=True), root, "bulb")
    y = q[:, 1].min()
    put(cyl((0, y - .020, .892), .088, .022, "#DDE6F0", "metal", rot=(82, 0, 0)), root, "bulb"); put(cyl((0, y - .033, .890), .074, .010, "#F4FAFF", "shiny", rot=(82, 0, 0)), root, "bulb")
    put(cyl((0, y - .041, .889), .017, .008, DARK, rot=(82, 0, 0), bevel=.001), root, "bulb")
    for s in (-1, 1):
        put(tube([(s * .255, -.055, .655), (s * .262, -.130, .585), (s * .190, -.235, .500), (s * .050, body(0, .42) - .055, .415), (0, body(0, .40) - .060, .385)], .0125, "#2F6BD8", "shiny"), root)
        put(ball((s * .250, -.045, .665), .022, DARK, "shiny"), root)


COSTUME = {"doctor": doctor}


def dress(actor, name, collection):
    """Make one of the costumes and hang it on Otto's bones, switched off until `wear`."""
    skin = next(o for o in actor.arm.children if o.name.startswith("otto_body"))
    v = np.empty(len(skin.data.vertices) * 3, np.float32); skin.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
    v = v[v[:, 1] < 0]

    def body(x, z):                                                        # where the skin is, seen from the front
        near = np.hypot(v[:, 0] - x, v[:, 2] - z)
        return float(v[near < max(.02, near.min() + .005)][:, 1].min())
    root = trio.empty(f"wear_{name}")
    COSTUME[name](root, body)
    for o in list(root.children):
        rig.hang(o, actor.arm, o.get("bone") or "head")
        for q in (o, *o.children_recursive):
            q["costume"], q.hide_render, q.hide_viewport = name, True, True
            for c in q.users_collection:
                c.objects.unlink(q)
            collection.objects.link(q)
    bpy.data.objects.remove(root)


def wear(actor, name):
    """Put on one costume, none (None), or parts of several: {"courier": ("cap",), "banker": ()} - an empty tuple is all of it."""
    if getattr(actor, "worn", "?") == name:
        return
    actor.worn, parts = name, name if isinstance(name, dict) else {name: ()}
    for o in actor.arm.children_recursive:
        if "costume" in o:
            only = parts.get(o["costume"])
            own = [q.name.split(".")[0] for q in (o, o.parent) if q]
            o.hide_render = o.hide_viewport = only is None or bool(only) and not any(n in only for n in own)


_ = math
