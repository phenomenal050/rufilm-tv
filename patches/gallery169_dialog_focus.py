"""Gallery169: compact artwork settings and explicit D-pad navigation between lists and buttons."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery169 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)

# Group diagnostics only; every existing source and both loading actions
# remain directly accessible. Keep the original action dispatch unchanged.
a=s.index('    private void coverSettings(){')
b=s.index('    // All coverage state is owned by the UI thread.',a)
part=s[a:b]
old='String[] items={"Проверить вертикальные постеры","Карточки без постеров · "+missingPosters.size(),'
assert part.count(old)==1
part=part.replace(old,'String[] items={"Диагностика постеров · "+missingPosters.size()+" без постера",',1)
old=',"Как подбираются обложки"};'
assert part.count(old)==1
part=part.replace(old,'};',1)
start=part.index('        galleryDialog().setTitle("Обложки").setItems(items,(d,i)->{')
body=part.index('            if(i==0)showCoverCheck();',start)
end=part.rindex('        }).show();')
action=part[body:end]
part=part[:start]+'''        galleryDialog().setTitle("Обложки").setItems(items,(d,i)->{
            if(i==0)gallery169CoverDiagnostics();
            else gallery169CoverAction(i+1);
        }).show();
    }
    private void gallery169CoverDiagnostics(){
        galleryDialog().setTitle("Диагностика постеров")
            .setItems(new String[]{"Проверить вертикальные постеры",
                "Карточки без постеров · "+missingPosters.size(),"Как подбираются обложки"},(d,i)->
                gallery169CoverAction(i==2?13:i))
            .setNegativeButton("Назад",(d,w)->coverSettings()).show();
    }
    private void gallery169CoverAction(int i){
'''+action+'''    }
'''
s=s[:a]+part+s[b:]

# The old list wrap consumed DOWN on the final row even with action buttons.
# Preserve wrapping for pure menus; with buttons, explicitly route DOWN
# (or RIGHT on the last row) to the primary action, and UP back to the list.
a=s.index('                if(menuTree){\n                    if(list!=null&&returnPosition>=0){')
b=s.index('                return dialog;',a)
old=s[a:b]
assert 'dialog.setOnKeyListener' in old and 'list.setSelection(key==KeyEvent.KEYCODE_DPAD_UP?last:first);' in old
s=s[:a]+r'''                if(menuTree&&list!=null&&returnPosition>=0){
                    final int restore=returnPosition;
                    list.post(()->{
                        if(dialog.isShowing()&&restore<list.getCount()){
                            list.requestFocus();list.setSelection(restore);
                        }
                    });
                }
                final Button positive169=dialog.getButton(AlertDialog.BUTTON_POSITIVE);
                final Button negative169=dialog.getButton(AlertDialog.BUTTON_NEGATIVE);
                final Button neutral169=dialog.getButton(AlertDialog.BUTTON_NEUTRAL);
                final boolean actions169=gallery169ButtonReady(positive169)||gallery169ButtonReady(negative169)||gallery169ButtonReady(neutral169);
                if(menuTree||list!=null&&actions169){
                    final int[] lastList169={-1};
                    dialog.setOnKeyListener((d,key,event)->{
                        if(key==KeyEvent.KEYCODE_BACK&&menuTree&&parent!=null){
                            if(event.getAction()==KeyEvent.ACTION_UP&&!event.isCanceled()){
                                dialog.dismiss();
                                getWindow().getDecorView().post(parent);
                            }
                            return true;
                        }
                        if(list==null||list.getCount()==0)return false;
                        android.widget.ListAdapter adapter=list.getAdapter();
                        int first=0,last=list.getCount()-1;
                        while(first<list.getCount()&&!adapter.isEnabled(first))first++;
                        while(last>=0&&!adapter.isEnabled(last))last--;
                        if(first>last)return false;
                        View focused=dialog.getCurrentFocus();
                        boolean buttonFocus=focused!=null&&(focused==positive169||focused==negative169||focused==neutral169);
                        if(buttonFocus&&key==KeyEvent.KEYCODE_DPAD_UP){
                            if(event.getAction()==KeyEvent.ACTION_DOWN){
                                int back=lastList169[0]>=first&&lastList169[0]<=last?lastList169[0]:last;
                                list.requestFocus();
                                list.setSelection(back);
                                list.smoothScrollToPosition(back);
                            }
                            return true;
                        }
                        if(!list.hasFocus())return false;
                        int pos=list.getSelectedItemPosition();
                        if(pos<0)pos=list.getCheckedItemPosition();
                        if(pos<0)return false;
                        if(actions169&&pos==last&&(key==KeyEvent.KEYCODE_DPAD_DOWN||key==KeyEvent.KEYCODE_DPAD_RIGHT)){
                            Button target=gallery169ButtonReady(positive169)?positive169:
                                gallery169ButtonReady(negative169)?negative169:neutral169;
                            if(event.getAction()==KeyEvent.ACTION_DOWN&&gallery169ButtonReady(target)){
                                lastList169[0]=pos;
                                target.requestFocus();
                            }
                            return true;
                        }
                        if(menuTree&&((key==KeyEvent.KEYCODE_DPAD_UP&&pos==first)||
                            (!actions169&&key==KeyEvent.KEYCODE_DPAD_DOWN&&pos==last))){
                            if(event.getAction()==KeyEvent.ACTION_DOWN)
                                list.setSelection(key==KeyEvent.KEYCODE_DPAD_UP?last:first);
                            return true;
                        }
                        return false;
                    });
                    if(actions169){
                        Button[] ordered169={neutral169,negative169,positive169};
                        Button previous169=null;
                        for(Button button169:ordered169){
                            if(!gallery169ButtonReady(button169))continue;
                            button169.setFocusable(true);
                            button169.setFocusableInTouchMode(true);
                            if(button169.getId()==View.NO_ID)button169.setId(View.generateViewId());
                            if(previous169!=null){
                                previous169.setNextFocusRightId(button169.getId());
                                button169.setNextFocusLeftId(previous169.getId());
                            }
                            previous169=button169;
                        }
                    }
                }
'''+s[b:]
once('    private Runnable gallery161MenuParent;',
'''    private boolean gallery169ButtonReady(Button button){
        return button!=null&&button.getVisibility()==View.VISIBLE&&button.isEnabled();
    }
    private Runnable gallery161MenuParent;''')
# Buttons explicitly return to the preceding bulk screen. Preserve selections
# when backing out of the page-count screen.
once('''                gallery168SelectPages(chosen);
            }).setNegativeButton("Назад",null).show();''',
'''                prefs.edit().putInt("gallery_bulk168_mask",chosen).apply();
                gallery168SelectPages(chosen);
            }).setNegativeButton("Назад",(d,w)->coverSettings()).show();''')
once('''                gallery168Start(j);
            }).setNegativeButton("Назад",null).show();''',
'''                gallery168Start(j);
            }).setNegativeButton("Назад",(d,w)->gallery168SelectSections()).show();''')
p.write_text(s,encoding="utf-8")
print("Gallery169: compact cover menu and D-pad list/action navigation")
