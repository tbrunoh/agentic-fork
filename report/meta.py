import pikepdf
T="Where shopping agents may encounter chat: a website study across five African markets"
S="On the top 5,000 websites of Nigeria, Kenya, South Africa, Ghana and Egypt, 777 of 11,042 commercial or service website records showed a WhatsApp or Telegram signal and no web checkout detected by home page rules."
p=pikepdf.open('24-7-Agents-African-Web.pdf',allow_overwriting_input=True)
with p.open_metadata() as m:
    m['dc:title']=T; m['dc:creator']=['Tom Bruno']; m['dc:description']=S
p.docinfo['/Title']=T; p.docinfo['/Author']='Tom Bruno'; p.docinfo['/Subject']=S
p.docinfo['/Keywords']='24/7 agents, AI agents, African web, WhatsApp, mobile money, agentic commerce, robots.txt, Cloudflare, HTTP Archive, preregistration'
p.save('24-7-Agents-African-Web.pdf')
