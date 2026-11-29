import pikepdf
T="24/7 Agents and the African Web: In five African markets, one commercial website in 14 ends the sale in a chat app"
S="On the top 5,000 websites of Nigeria, Kenya, South Africa, Ghana and Egypt, one commercial site in 14 sends buyers to WhatsApp or Telegram with no web checkout; in the United States, 2 of 1,885 do."
p=pikepdf.open('24-7-Agents-African-Web.pdf',allow_overwriting_input=True)
with p.open_metadata() as m:
    m['dc:title']=T; m['dc:creator']=['Tom Bruno']; m['dc:description']=S
p.docinfo['/Title']=T; p.docinfo['/Author']='Tom Bruno'; p.docinfo['/Subject']=S
p.docinfo['/Keywords']='24/7 agents, AI agents, African web, WhatsApp, mobile money, agentic commerce, robots.txt, Cloudflare, HTTP Archive, preregistration'
p.save('24-7-Agents-African-Web.pdf')
