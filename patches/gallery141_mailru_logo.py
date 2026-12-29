from pathlib import Path
import sys
import xml.etree.ElementTree as ET

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")
source = Path(__file__).with_name("mail-ru-logo-2018.svg")
svg = ET.parse(source).getroot()
assert svg.attrib["viewBox"] == "0 0 115 44"
ns = "http://schemas.android.com/apk/res/android"
ET.register_namespace("android", ns)
def a(name):
    return "{" + ns + "}" + name

vector = ET.Element("vector", {a("width"): "73dp", a("height"): "28dp",
    a("viewportWidth"): "115", a("viewportHeight"): "44"})
def walk(node, color="#000000", rule="nonzero"):
    color = node.get("fill", color)
    rule = node.get("fill-rule", rule)
    assert "transform" not in node.attrib
    tag = node.tag.rsplit("}", 1)[-1]
    assert tag in ("svg", "g", "path")
    if tag == "path" and color != "none":
        if len(color) == 4 and color.startswith("#"):
            color = "#" + "".join(c * 2 for c in color[1:])
        ET.SubElement(vector, "path", {a("fillColor"): color,
            a("fillType"): "evenOdd" if rule == "evenodd" else "nonZero",
            a("pathData"): node.attrib["d"]})
    for child in node:
        walk(child, color, rule)

walk(svg)
assert len(vector) == 3
drawable = p.parents[4] / "res" / "drawable"
drawable.mkdir(parents=True, exist_ok=True)
ET.ElementTree(vector).write(drawable / "gallery141_mailru_logo.xml",
    encoding="utf-8", xml_declaration=True)

anchor = '    private void sidebarProviderIcon(Button b,String provider){\n        if("U-TV".equals(provider)){'
replacement = '''    private void sidebarProviderIcon(Button b,String provider){
        if("Mail.ru".equalsIgnoreCase(provider)||"Мой Мир".equals(provider)){
            try{
                android.graphics.drawable.Drawable icon=getDrawable(R.drawable.gallery141_mailru_logo);
                if(icon!=null){
                    icon=icon.mutate();
                    icon.setBounds(0,0,dp(73),dp(28));
                    b.setCompoundDrawableTintList(null);
                    b.setText("");
                    b.setCompoundDrawables(icon,null,null,null);
                    b.setCompoundDrawablePadding(0);
                    b.setGravity(Gravity.CENTER);
                    b.setContentDescription("Mail.ru");
                }
            }catch(Exception ignored){}
            return;
        }
        if("U-TV".equals(provider)){'''
assert s.count(anchor) == 1, ("Gallery141 Mail.ru icon anchor", s.count(anchor))
p.write_text(s.replace(anchor, replacement, 1), encoding="utf-8")
