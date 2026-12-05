import pathlib
d=pathlib.Path(__file__).parent
parts=[d/'head.css.html',d/'extra.css.html',d/'body.html',d/'data1.js',d/'data2.js',d/'data3.js',d/'app.js']
out='\n'.join(p.read_text(encoding='utf8') for p in parts)
(d.parent/'index.html').write_text(out,encoding='utf8')
print(len(out))
