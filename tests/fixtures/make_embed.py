# Rebuild the window.BLEND_ROOMS line in index.html from the fixture images: python3 tests/fixtures/make_embed.py
import base64, json, os
f=os.path.dirname(os.path.abspath(__file__))+'/'; p=os.path.normpath(f+'../../index.html')
rooms=[('living','Living room'),('kitchen','Kitchen'),('garden','Garden'),('bedroom','Bedroom'),('library','Library'),('beach','Beach'),
       ('scene_house','House'),('scene_backyard','Backyard'),('scene_beach','Beach')]
ext=lambda i: '.png' if i.startswith('scene_') else '.jpg'
arr=[{'id':i,'name':n,'src':'data:image/'+('png' if ext(i)=='.png' else 'jpeg')+';base64,'+base64.b64encode(open(f+i+ext(i),'rb').read()).decode()} for i,n in rooms]
s=open(p).read(); a=s.index('window.BLEND_ROOMS='); b=s.index('\n',a)
b=s.index('</script>',a); s=s[:a]+'window.BLEND_ROOMS='+json.dumps(arr,separators=(',',':'))+';'+s[b:]
open(p,'w').write(s); print(len(s))
