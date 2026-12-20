"""Blender 5.3 context for the 42 exterior detail modules."""
from pathlib import Path
import bpy, collections, json, math, os, sys, time
from mathutils import Vector, Matrix, Euler, Quaternion

ROOT = Path(__file__).resolve().parent.parent
D = bpy.data

def say(*args):
    print("ECNU", *args, flush=True)
