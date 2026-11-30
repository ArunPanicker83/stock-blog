import sys
MARK='/* rated stocks removed */'
SHEET_OLD="""'+(hasScr?'<a href="#screener">'+svg('sc')+'Market Explorer</a>':'<a href="https://investpulse.uk/#screener" target="_blank" rel="noopener">'+svg('sc')+'Market Explorer ↗</a>')+'<a href="#archive">"""
R=[(',["stocks","#stocks","Rated Stocks","st"]]',']'),
 ("""<a href="#stocks" data-nav="stocks">'+svg('st')+'Rated</a>""",
  """'+(hasScr?'<a href="#screener" data-nav="screener">'+svg('sc')+'Explorer</a>':'<a href="https://investpulse.uk/#screener" target="_blank" rel="noopener">'+svg('sc')+'Explorer ↗</a>')+'"""),
 (SHEET_OLD,"""'+'<a href="#archive">"""),
 ('h==="table"?"stocks"','(h==="table"||h0==="stocks")?"home"'),
 ('/* watchlist switched off for now */',MARK+'\n#table,.view[data-view=stocks]{display:none!important}\n/* watchlist switched off for now */'),
]
for f in sys.argv[1:]:
    s=open(f).read()
    if MARK in s: print(f,'already');continue
    for a,b in R:
        assert s.count(a)==1,(f,a,s.count(a)); s=s.replace(a,b)
    open(f,'w').write(s);print(f,'patched')
