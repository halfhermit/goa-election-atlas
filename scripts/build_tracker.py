import json
D=json.load(open('/tmp/build/data.json'))
r22={r[0]:r for r in [e for e in D['E'] if e['y']==2022][0]['rows']}
DEF={6,7,8,13,15,24,28,31}  # joined BJP 14 Sep 2022
S_DEF='https://en.wikipedia.org/wiki/8th_Goa_Assembly'
seats=[]
for no in range(1,41):
    r=r22[no]; cur=r[3]; note=''
    if no in DEF: cur='BJP'; note='Elected for Congress in 2022, joined BJP on 14 Sep 2022'
    mla=r[2]
    if no==21: cur='VACANT'; mla='Vacant'; note='Ravi Naik (BJP) died on 15 Oct 2025. The by-election was cancelled by the High Court on 8 Apr 2026 because less than a year of the term was left.'
    seats.append(dict(no=no,name=r[1],mla=mla,party=cur,p22=r[3],w22=r[2],margin=r[6],ru=r[4],rp=r[5],note=note,asp=[]))
def asp(no,**k): seats[no-1]['asp'].append(k)
asp(38,name='Vinay Tendulkar, Deepak Pauskar, Vilas Gauns Dessai, Vinayak Gauns, Ramakant Gaonkar, Milind Dessai',party='BJP',status='Seeking ticket',text='Six BJP aspirants asked the party to pick one of them and promised to back whoever is chosen.',src='https://goemkarponn.com/six-bjp-aspirants-join-hands-in-sanvordem-seek-common-candidate-for-2027-assembly-polls/',date='2026-12-07')
asp(17,name='11 applicants (names not published)',party='INC',status='Seeking ticket',text='Congress received 11 applications for the Chief Minister\'s seat.',src='https://www.prudentmedia.in/politics/11-aspirants-eye-sawant-s-sanquelim-seat-as-congress-gets-240-applications/39314.html',date='2026-12-10')
asp(10,name='Carlos Alvares Ferreira (sitting MLA)',party='INC',status='Seeking ticket',text='Only Congress applicant for the seat.',src='https://www.prudentmedia.in/politics/11-aspirants-eye-sawant-s-sanquelim-seat-as-congress-gets-240-applications/39314.html',date='2026-12-10')
asp(36,name="Altone D'Costa (sitting MLA)",party='INC',status='Seeking ticket',text='Only Congress applicant for the seat.',src='https://www.prudentmedia.in/politics/11-aspirants-eye-sawant-s-sanquelim-seat-as-congress-gets-240-applications/39314.html',date='2026-12-10')
for no in [6,37,28,27,5,1]:
    asp(no,name='10 to 14 applicants (names not published)',party='INC',status='Seeking ticket',text='One of the seats with the most Congress applications.',src='https://www.prudentmedia.in/politics/11-aspirants-eye-sawant-s-sanquelim-seat-as-congress-gets-240-applications/39314.html',date='2026-12-10')
alliances=[
 dict(name='BJP + MGP',parties=['BJP','MGP'],status='Agreed in principle',text='Ruling alliance expected to continue. Bargaining over 2 to 3 seats is reported.',src='https://navhindtimes.in/editorial/alliance-algebra/',date='2026-12-01'),
 dict(name='Congress + Goa Forward',parties=['INC','GFP'],status='Agreed in principle',text='Seat sharing pending. Goa Forward is reported to want 7 to 8 seats; Canacona and Siolim are disputed.',src='https://navhindtimes.in/editorial/alliance-algebra/',date='2026-12-01'),
 dict(name='Congress + RGP',parties=['INC','RGP'],status='Announced',text='RGP is split between camps led by Viresh Borkar and Manoj Parab, who both claim the party.',src='https://navhindtimes.in/editorial/alliance-algebra/',date='2026-12-01'),
 dict(name='AAP',parties=['AAP'],status='Likely alone',text='AAP and Goa Forward announced a "Goa First" alliance on 13 Sep 2026. By December, reports say Goa Forward is with Congress and AAP is set to contest alone.',src='https://theprint.in/india/aap-gfp-announce-alliance-for-2027-goa-assembly-polls/3041686/',date='2026-12-01'),
]
dates=[
 dict(d='2026-02-21',t='Final voter roll after special revision: 10,57,566 electors',src='https://ceogoa.nic.in/PDF/SIR2026/press-note-Final-publication.pdf',done=True),
 dict(d='2026-04-08',t='High Court cancels the Ponda by-election; seat stays vacant',src='https://www.barandbench.com/news/bombay-high-court-quashes-election-commission-decision-to-hold-byelection-for-goas-ponda',done=True),
 dict(d='2026-10-29',t='High Court stays the ST population figure for reserving seats',src='',done=True),
 dict(d='2026-12-12',t='Congress screening panel reviews 240 ticket applications',src='https://navhindtimes.in/goanews/cong-screening-panel-reviews-240-aspirants-for-2027-polls/',done=True),
 dict(d='2027-01',t='Election Commission expected to announce poll dates',src='https://www.oneindia.com/india/eci-likely-to-announce-election-dates-for-up-punjab-goa-manipur-and-uttarakhand-in-january-2027-8255079.html',done=False),
 dict(d='2027-02',t='Polling expected (date not yet announced)',src='https://en.wikipedia.org/wiki/2027_Goa_Legislative_Assembly_election',done=False),
 dict(d='2027-03-14',t='Term of the current Assembly ends',src='https://www.barandbench.com/news/bombay-high-court-quashes-election-commission-decision-to-hold-byelection-for-goas-ponda',done=False),
]
news=[
 dict(d='2026-12-12',t='Congress screening committee reviews 240 aspirants; final list to go to the party\'s Central Election Committee',src='https://navhindtimes.in/goanews/cong-screening-panel-reviews-240-aspirants-for-2027-polls/',pub='Navhind Times'),
 dict(d='2026-12-10',t='Congress gets 240 ticket applications; 11 for Sanquelim, the Chief Minister\'s seat',src='https://www.prudentmedia.in/politics/11-aspirants-eye-sawant-s-sanquelim-seat-as-congress-gets-240-applications/39314.html',pub='Prudent Media'),
 dict(d='2026-12-07',t='Six BJP aspirants in Sanvordem seek a common candidate',src='https://goemkarponn.com/six-bjp-aspirants-join-hands-in-sanvordem-seek-common-candidate-for-2027-assembly-polls/',pub='Goemkarponn'),
 dict(d='2026-12-01',t='Alliance picture: BJP–MGP and Congress–GFP agreed in principle, AAP likely alone, RGP split',src='https://navhindtimes.in/editorial/alliance-algebra/',pub='Navhind Times'),
 dict(d='2026-11-30',t='Girish Chodankar (Congress) says he will contest in 2027; seat to be announced',src='https://www.prudentmedia.in/politics/girish-to-contest-2027-polls-but-which-constituency/39187.html',pub='Prudent Media'),
 dict(d='2026-09-13',t='AAP and Goa Forward announce "Goa First" alliance',src='https://theprint.in/india/aap-gfp-announce-alliance-for-2027-goa-assembly-polls/3041686/',pub='ThePrint'),
 dict(d='2026-05-15',t='Supreme Court closes plea against the Ponda by-poll cancellation after the petitioner\'s death',src='https://www.thegoan.net/goa-news/%EF%BB%BFsc-closes-plea-against-ponda-bypoll-cancellation/148270.html',pub='The Goan'),
]
T=dict(updated='2026-12-13',termEnd='2027-03-14',seats=seats,alliances=alliances,dates=dates,news=news,
 strength=[['BJP',27,'gov'],['MGP',2,'gov'],['IND',3,'gov'],['INC',3,'opp'],['AAP',2,'opp'],['GFP',1,'opp'],['RGP',1,'opp'],['VACANT',1,'']])
assert sum(s[1] for s in T['strength'])==40
from collections import Counter
print(Counter(s['party'] for s in seats))
json.dump(T,open('/tmp/build/tracker.json','w'),separators=(',',':'))
