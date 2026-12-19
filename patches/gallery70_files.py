"""Open an authorized local media document in the same native player."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise ValueError(f"Gallery.70 file anchor {s.count(a)}: {a[:120]}")
 s=s.replace(a,b,1)
once('    private void showAppMenu() {','''    private static final int GALLERY_LOCAL_VIDEO_REQUEST=7043;
    private void gallerySelectLocalVideo(){
        Intent pick=new Intent(Intent.ACTION_OPEN_DOCUMENT);
        pick.addCategory(Intent.CATEGORY_OPENABLE);
        pick.setType("video/*");
        pick.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
        try{startActivityForResult(pick,GALLERY_LOCAL_VIDEO_REQUEST);}
        catch(android.content.ActivityNotFoundException e){
            Toast.makeText(this,"На устройстве нет системного выбора файлов",Toast.LENGTH_LONG).show();
        }
    }
    private void showAppMenu() {''')
once('"Обновить списки рекламы","Диагностика","Производительность и кэш"};',
     '"Обновить списки рекламы","Диагностика","Производительность и кэш","Открыть видеофайл"};')
once('                case 6:galleryCacheDialog();break;','                case 6:galleryCacheDialog();break;\n                case 7:gallerySelectLocalVideo();break;')
once('        super.onActivityResult(requestCode, resultCode, data);','''        super.onActivityResult(requestCode, resultCode, data);
        if(requestCode==GALLERY_LOCAL_VIDEO_REQUEST){
            if(resultCode==RESULT_OK&&data!=null&&data.getData()!=null&&"content".equals(data.getData().getScheme())){
                Intent playerIntent=new Intent(this,NativePlayerActivity.class);
                playerIntent.setData(data.getData());
                playerIntent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                playerIntent.putExtra(NativePlayerActivity.EXTRA_LOCAL_VIDEO,true);
                startActivity(playerIntent);
            }
            return;
        }''')
p.write_text(s)
