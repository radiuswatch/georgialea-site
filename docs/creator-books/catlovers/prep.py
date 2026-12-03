# Coloring pages -> pure black & white at 300 DPI for a 7.45 x 9.98 in art box (2235 x 2994 px).
import sys
from PIL import Image
i=sys.argv[1]
im=Image.open('raw/%s.png'%i).convert('L').resize((2235,2994),Image.LANCZOS)
bw=im.point(lambda v:255 if v>150 else 0).convert('1')
bw.save('pages/%s.png'%i,dpi=(300,300),optimize=True)
