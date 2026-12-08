#!/usr/bin/env python3
"""Build382: narrowly scoped WebView lifecycle and DOM null-safety fixes from Build377."""
from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")

def once(a,b):
    global s
    if s.count(a)!=1:
        raise SystemExit("Expected exactly one anchor: "+a[:100])
    s=s.replace(a,b,1)

once("document.head.appendChild(st);","var root=document.head||document.documentElement;if(root)root.appendChild(st);")
s=s.replace("(document.head||document.documentElement).appendChild(st);",
            "if(document.head||document.documentElement)(document.head||document.documentElement).appendChild(st);")
once("if (nativePlayerLaunching && web != null) web.onPause();","if (web != null) web.onPause();")

# Keep this experiment out of the production updater.
once("else if (which == 4) AppUpdateManager.check(MainActivity.this);",
     'else if (which == 4) Toast.makeText(this,"Экспериментальная сборка: обновление вручную",Toast.LENGTH_LONG).show();')
p.write_text(s,encoding="utf-8")
print("Build382: WebView lifecycle and DOM null-safety fixes applied.")
