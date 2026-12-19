"""Gallery.70 – focused, overflow-only native TextView title marquee."""
from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding='utf-8')
def once(a,b):
 global s
 if s.count(a)!=1:raise ValueError(f'Gallery.70 anchor {s.count(a)}: {a[:120]}')
 s=s.replace(a,b,1)
# Install after each theme has finished configuring its text and focus listeners.
once('    private FrameLayout sceneCard(org.json.JSONObject item,int position,int width,int height,int gap,float type){',
     Path(__file__).with_name('gallery70.java.inc').read_text(encoding='utf-8')+'\n    private FrameLayout sceneCard(org.json.JSONObject item,int position,int width,int height,int gap,float type){')
once('''            else galleryClock.postDelayed(pendingPreview,160);
        });
        return card;
    }
    // Single window-sized background''',
     '''            else galleryClock.postDelayed(pendingPreview,160);
        });
        attachCardTitleMarquee(card,label);
        return card;
    }
    // Single window-sized background''')
once('''                if(focused)previewClassic(poster,target);
            });
        }
        return card;''',
     '''                if(focused)previewClassic(poster,target);
            });
            attachCardTitleMarquee(card,name);
        }
        return card;''')
p.write_text(s,encoding='utf-8')
