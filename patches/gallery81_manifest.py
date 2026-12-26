from pathlib import Path
import sys
p=Path(sys.argv[1]); s=p.read_text(); assert s.count('</application>')==1
p.write_text(s.replace('</application>','<activity android:name="tv.rufilm.app.GalleryArtworkImportActivity" android:exported="false" />\n    </application>'))
