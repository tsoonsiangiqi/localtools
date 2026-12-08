"""Calculators: calc/<slug>.html, each with its own installable web-app manifest (calc/<slug>.webmanifest),
so a visitor can install just that calculator on their computer or phone. Also writes calc/index.html.
Run after build_pages.py (uses NAV/FOOT)."""
import json, pathlib, html, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_pages import NAV, FOOT, SITE, BRAND  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'calc'; OUT.mkdir(exist_ok=True)
e = html.escape

IN = 'style="font-size:16px;padding:9px 11px;border:1px solid var(--line);border-radius:9px;width:150px"'
def num(id, label, val='', step='any', extra=''):
    return f'<label class="opt">{label}<input type="number" inputmode="decimal" id="{id}" value="{val}" step="{step}" {IN} {extra}></label>'
def date(id, label):
    return f'<label class="opt">{label}<input type="date" id="{id}" {IN}></label>'
def sel(id, label, opts):
    o = ''.join(f'<option value="{v}">{t}</option>' for v, t in opts)
    return f'<label class="opt">{label}<select id="{id}" style="font-size:16px;padding:9px;border-radius:9px">{o}</select></label>'

CALCS = {
'percentage-calculator': dict(
  icon='％', name='Percentage Calculator', short='Percentage',
  title='Percentage Calculator – What Is X% of Y, Percent Change, Free | PDFfoto',
  desc='Free percentage calculator: find X% of a number, what percent one number is of another, and percentage increase or decrease. Instant answers with the formula shown.',
  sub='Three everyday percentage questions, answered as you type.',
  form=f'''<div class="calc-block"><h3>What is X% of Y?</h3><div class="row">{num('a1','X (%)','15')}{num('b1','Y','80')}</div><p class="ans" id="r1"></p></div>
  <div class="calc-block"><h3>X is what percent of Y?</h3><div class="row">{num('a2','X','12')}{num('b2','Y','48')}</div><p class="ans" id="r2"></p></div>
  <div class="calc-block"><h3>Percentage change from X to Y</h3><div class="row">{num('a3','From','50')}{num('b3','To','65')}</div><p class="ans" id="r3"></p></div>''',
  js='''const v=id=>parseFloat($(id).value);
function calc(){
  const a1=v('a1'),b1=v('b1'),a2=v('a2'),b2=v('b2'),a3=v('a3'),b3=v('b3');
  $('r1').innerHTML=isFinite(a1*b1)?`${fmt(a1)}% of ${fmt(b1)} = <b>${fmt(a1*b1/100)}</b><small>Formula: ${fmt(b1)} × ${fmt(a1)} ÷ 100</small>`:'';
  $('r2').innerHTML=isFinite(a2/b2)&&b2?`${fmt(a2)} is <b>${fmt(a2/b2*100)}%</b> of ${fmt(b2)}<small>Formula: ${fmt(a2)} ÷ ${fmt(b2)} × 100</small>`:'';
  const ch=(b3-a3)/Math.abs(a3)*100;
  $('r3').innerHTML=isFinite(ch)&&a3?`${ch>=0?'Increase':'Decrease'} of <b>${fmt(Math.abs(ch))}%</b> (${ch>=0?'+':'−'}${fmt(Math.abs(b3-a3))})<small>Formula: (${fmt(b3)} − ${fmt(a3)}) ÷ |${fmt(a3)}| × 100</small>`:'';
}''',
  steps=['Pick the question you want to answer.', 'Type the two numbers.', 'The answer and the formula appear instantly.'],
  faq=[('How do I calculate a percentage of a number?', 'Multiply the number by the percentage and divide by 100. For example, 15% of 80 = 80 × 15 ÷ 100 = 12.'),
       ('How do I work out what percent one number is of another?', 'Divide the first number by the second and multiply by 100. For example, 12 is 12 ÷ 48 × 100 = 25% of 48.'),
       ('How do I calculate percentage increase or decrease?', 'Subtract the old value from the new value, divide by the old value and multiply by 100. From 50 to 65 is a 30% increase.')]),

'age-calculator': dict(
  icon='🎂', name='Age Calculator', short='Age',
  title='Age Calculator – Exact Age in Years, Months and Days, Free | PDFfoto',
  desc='Free age calculator: enter a date of birth to get exact age in years, months and days, total days lived and days until the next birthday.',
  sub='Exact age in years, months and days, plus your next birthday.',
  form=f'<div class="row">{date("dob","Date of birth")}{date("on","Age on")}</div><div class="result" id="out"></div>',
  js='''$('on').value ||= new Date().toISOString().slice(0,10);
function calc(){
  const d=$('dob').value, o=$('on').value; if(!d||!o){$('out').innerHTML='<p class="hint">Enter a date of birth.</p>';return;}
  const b=new Date(d+'T00:00'), t=new Date(o+'T00:00'); if(t<b){$('out').innerHTML='<p class="hint">The second date must be after the birth date.</p>';return;}
  let y=t.getFullYear()-b.getFullYear(), m=t.getMonth()-b.getMonth(), dd=t.getDate()-b.getDate();
  if(dd<0){m--; dd+=new Date(t.getFullYear(),t.getMonth(),0).getDate();}
  if(m<0){y--; m+=12;}
  const days=Math.round((t-b)/864e5);
  let nb=new Date(t.getFullYear(),b.getMonth(),b.getDate()); if(nb<t) nb.setFullYear(nb.getFullYear()+1);
  const until=Math.round((nb-t)/864e5);
  $('out').innerHTML=`<p class="big">${y} years, ${m} months, ${dd} days</p>
   <div class="kv"><span>Total months</span><b>${fmt(y*12+m)}</b><span>Total weeks</span><b>${fmt(Math.floor(days/7))}</b><span>Total days</span><b>${fmt(days)}</b>
   <span>Next birthday</span><b>${until===0?'Today! 🎉':'in '+fmt(until)+' days ('+nb.toLocaleDateString(undefined,{weekday:'long'})+')'}</b></div>`;
}''',
  steps=['Enter the date of birth.', 'Leave “Age on” as today, or pick another date.', 'Read the exact age, total days and next birthday.'],
  faq=[('How is exact age calculated?', 'We count full years, then full months, then the remaining days between the two dates, taking the real length of each month into account.'),
       ('Can I calculate age on a past or future date?', 'Yes. Change the “Age on” date, for example to check age on an application deadline.')]),

'days-between-dates': dict(
  icon='📅', name='Days Between Dates Calculator', short='Date',
  title='Days Between Dates Calculator – Count Days, Weeks, Workdays | PDFfoto',
  desc='Free date calculator: count the days between two dates, including weekdays (business days) and weeks, or add and subtract days from a date.',
  sub='Count days, weeks and working days between two dates, or add days to a date.',
  form=f'''<div class="calc-block"><h3>Days between two dates</h3><div class="row">{date("d1","Start date")}{date("d2","End date")}<label class="opt"><input type="checkbox" id="incl"> Include end date</label></div><div class="result" id="out"></div></div>
  <div class="calc-block"><h3>Add or subtract days</h3><div class="row">{date("d3","Date")}{sel("op","",[("1","+ Add"),("-1","− Subtract")])}{num("n","Days","30","1")}</div><p class="ans" id="r2"></p></div>''',
  js='''const today=new Date().toISOString().slice(0,10); $('d1').value ||= today; $('d3').value ||= today;
if(!$('d2').value){const x=new Date(); x.setMonth(x.getMonth()+1); $('d2').value=x.toISOString().slice(0,10);}
function calc(){
  const a=new Date($('d1').value+'T00:00'), b=new Date($('d2').value+'T00:00');
  if(isFinite(a)&&isFinite(b)){
    let [s,e]=a<=b?[a,b]:[b,a]; let days=Math.round((e-s)/864e5)+($('incl').checked?1:0);
    let work=0; const c=new Date(s); for(let i=0;i<days;i++){const w=c.getDay(); if(w&&w<6) work++; c.setDate(c.getDate()+1);}
    $('out').innerHTML=`<p class="big">${fmt(days)} days</p><div class="kv"><span>Weeks</span><b>${Math.floor(days/7)} weeks ${days%7} days</b><span>Weekdays (Mon–Fri)</span><b>${fmt(work)}</b><span>Weekend days</span><b>${fmt(days-work)}</b><span>Approx. months</span><b>${fmt(days/30.4375)}</b></div>`;
  }
  const d=new Date($('d3').value+'T00:00'), n=parseInt($('n').value)||0;
  if(isFinite(d)){ d.setDate(d.getDate()+n*(+$('op').value)); $('r2').innerHTML=`<b>${d.toLocaleDateString(undefined,{weekday:'long',year:'numeric',month:'long',day:'numeric'})}</b>`; }
}''',
  steps=['Pick a start and end date.', 'Tick “Include end date” if both days count.', 'See days, weeks and working days. Use the second box to add or subtract days.'],
  faq=[('How many days are between two dates?', 'Pick both dates and the calculator counts the days. By default the start day is counted and the end day is not, like most deadline calculations.'),
       ('Does it count business days?', 'Yes. Weekdays (Monday to Friday) are shown separately. Public holidays are not removed because they differ by country.')]),

'bmi-calculator': dict(
  icon='⚖️', name='BMI Calculator', short='BMI',
  title='BMI Calculator – Body Mass Index for Adults, kg/cm or lb/ft | PDFfoto',
  desc='Free BMI calculator for adults. Enter height and weight in metric or imperial units to see your body mass index and WHO weight category.',
  sub='Body mass index for adults, in metric or imperial units.',
  form=f'''<div class="row">{sel("unit","Units",[("m","Metric (cm, kg)"),("i","Imperial (ft, in, lb)")])}</div>
  <div class="row" id="metric">{num("cm","Height (cm)","170")}{num("kg","Weight (kg)","65")}</div>
  <div class="row" id="imp" hidden>{num("ft","Height (ft)","5")}{num("inch","(in)","7")}{num("lb","Weight (lb)","145")}</div>
  <div class="result" id="out"></div>''',
  js='''function calc(){
  const imp=$('unit').value==='i'; $('metric').hidden=imp; $('imp').hidden=!imp;
  const m=imp?((+$('ft').value||0)*12+(+$('inch').value||0))*0.0254:(+$('cm').value)/100;
  const kg=imp?(+$('lb').value)*0.45359237:+$('kg').value;
  const bmi=kg/(m*m); if(!isFinite(bmi)||bmi<=0){$('out').innerHTML='';return;}
  const cat=bmi<18.5?['Underweight','#2e90fa']:bmi<25?['Healthy weight','#12b76a']:bmi<30?['Overweight','#f79009']:['Obesity','#f04438'];
  const lo=18.5*m*m, hi=24.9*m*m, f=x=>imp?fmt(x/0.45359237)+' lb':fmt(x)+' kg';
  $('out').innerHTML=`<p class="big">BMI ${bmi.toFixed(1)} · <span style="color:${cat[1]}">${cat[0]}</span></p>
   <div class="kv"><span>Healthy weight range for your height</span><b>${f(lo)} – ${f(hi)}</b></div>
   <p class="hint">WHO adult categories: under 18.5 underweight · 18.5–24.9 healthy · 25–29.9 overweight · 30+ obesity. BMI does not account for muscle, age or sex and is not a diagnosis; for children and teens, ask a doctor about BMI-for-age charts.</p>`;
}''',
  steps=['Choose metric or imperial units.', 'Enter your height and weight.', 'Read your BMI, its WHO category and the healthy weight range for your height.'],
  faq=[('How is BMI calculated?', 'BMI = weight in kilograms ÷ (height in metres)². For example, 65 kg and 1.70 m gives 65 ÷ 2.89 = 22.5.'),
       ('What is a healthy BMI?', 'For adults, the WHO classes 18.5 to 24.9 as a healthy weight. BMI is a screening number, not a diagnosis.')]),

'loan-calculator': dict(
  icon='🏦', name='Loan & Mortgage Calculator', short='Loan',
  title='Loan Calculator – Monthly Payment, Mortgage & Car Loan, Free | PDFfoto',
  desc='Free loan and mortgage calculator: monthly payment, total interest and a year-by-year amortization schedule for home, car and personal loans.',
  sub='Monthly payment, total interest and a yearly schedule for any loan.',
  form=f'''<div class="row">{num("amt","Loan amount","300000")}{num("rate","Interest rate (% per year)","4.5")}{num("yrs","Term (years)","30")}</div>
  <div class="result" id="out"></div>''',
  js='''function calc(){
  const P=+$('amt').value, r=(+$('rate').value)/1200, n=Math.round((+$('yrs').value)*12);
  if(!(P>0&&n>0)){$('out').innerHTML='';return;}
  const pay=r?P*r/(1-Math.pow(1+r,-n)):P/n; let bal=P, rows='', yi=0, yp=0;
  for(let k=1;k<=n;k++){const i=bal*r, p=pay-i; bal=Math.max(0,bal-p); yi+=i; yp+=p;
    if(k%12===0||k===n){rows+=`<tr><td>${Math.ceil(k/12)}</td><td>${fmt(yp)}</td><td>${fmt(yi)}</td><td>${fmt(bal)}</td></tr>`; yi=yp=0;}}
  $('out').innerHTML=`<p class="big">${fmt(pay)} per month</p><div class="kv"><span>Total paid</span><b>${fmt(pay*n)}</b><span>Total interest</span><b>${fmt(pay*n-P)}</b></div>
   <details style="margin-top:10px"><summary>Year-by-year schedule</summary><table class="tbl"><tr><th>Year</th><th>Principal</th><th>Interest</th><th>Balance</th></tr>${rows}</table></details>
   <p class="hint">Estimate only, for a fixed-rate loan with equal monthly payments. Fees, insurance and taxes are not included; your lender's figures are final.</p>`;
}''',
  steps=['Enter the loan amount, yearly interest rate and term.', 'See the monthly payment and the total interest.', 'Open the schedule to see how the balance falls each year.'],
  faq=[('How is a monthly loan payment calculated?', 'For a fixed-rate loan, payment = P × r ÷ (1 − (1 + r)^−n), where P is the amount, r the monthly rate and n the number of months.'),
       ('Does it work for mortgages and car loans?', 'Yes, for any fixed-rate loan repaid in equal monthly instalments. Fees, insurance and taxes are not included.')]),

'compound-interest-calculator': dict(
  icon='📈', name='Compound Interest Calculator', short='Interest',
  title='Compound Interest Calculator – With Monthly Contributions, Free | PDFfoto',
  desc='Free compound interest calculator with monthly contributions. See future value, total contributions and interest earned, year by year.',
  sub='See how savings grow with compound interest and regular deposits.',
  form=f'''<div class="row">{num("p","Starting amount","10000")}{num("c","Monthly deposit","200")}{num("r","Interest rate (% per year)","5")}{num("y","Years","10")}
  {sel("f","Compounding",[("12","Monthly"),("4","Quarterly"),("1","Yearly"),("365","Daily")])}</div><div class="result" id="out"></div>''',
  js='''function calc(){
  const P=+$('p').value||0, C=+$('c').value||0, R=(+$('r').value||0)/100, Y=+$('y').value||0, F=+$('f').value;
  if(Y<=0){$('out').innerHTML='';return;}
  let bal=P, dep=P, rows='';
  for(let m=1;m<=Math.round(Y*12);m++){ bal*=Math.pow(1+R/F,F/12); bal+=C; dep+=C;
    if(m%12===0) rows+=`<tr><td>${m/12}</td><td>${fmt(dep)}</td><td>${fmt(bal-dep)}</td><td>${fmt(bal)}</td></tr>`; }
  $('out').innerHTML=`<p class="big">${fmt(bal)}</p><div class="kv"><span>Total deposits</span><b>${fmt(dep)}</b><span>Interest earned</span><b>${fmt(bal-dep)}</b></div>
   <details style="margin-top:10px"><summary>Year-by-year growth</summary><table class="tbl"><tr><th>Year</th><th>Deposits</th><th>Interest</th><th>Balance</th></tr>${rows}</table></details>
   <p class="hint">Assumes a constant rate and deposits at the end of each month. Real returns vary; this is an estimate, not financial advice.</p>`;
}''',
  steps=['Enter the starting amount and how much you add each month.', 'Enter the yearly interest rate, years and compounding.', 'See the future balance and how much of it is interest.'],
  faq=[('What is compound interest?', 'Interest that is added to the balance, so later interest is earned on earlier interest as well as on your deposits.'),
       ('What is the formula for compound interest?', 'Without deposits, A = P × (1 + r/n)^(n×t). With monthly deposits, the calculator adds each deposit and compounds month by month.')]),

'discount-calculator': dict(
  icon='🏷️', name='Discount Calculator', short='Discount',
  title='Discount Calculator – Sale Price, % Off and Tax, Free | PDFfoto',
  desc='Free discount calculator: find the sale price after a percentage off, how much you save, with an optional second discount and sales tax/GST.',
  sub='Sale price after % off, with an optional extra discount and tax.',
  form=f'''<div class="row">{num("pr","Original price","120")}{num("d1","Discount (%)","25")}{num("d2","Extra discount (%)","")}{num("tx","Tax / GST (%)","")}</div><div class="result" id="out"></div>''',
  js='''function calc(){
  const p=+$('pr').value, a=+$('d1').value||0, b=+$('d2').value||0, t=+$('tx').value||0; if(!(p>0)){$('out').innerHTML='';return;}
  const sale=p*(1-a/100)*(1-b/100), fin=sale*(1+t/100);
  $('out').innerHTML=`<p class="big">${fmt(fin)}</p><div class="kv"><span>Price after discount</span><b>${fmt(sale)}</b><span>You save</span><b>${fmt(p-sale)} (${fmt((1-sale/p)*100)}%)</b>${t?`<span>Tax added</span><b>${fmt(fin-sale)}</b>`:''}</div>
   ${b?'<p class="hint">Two discounts are applied one after the other, so 25% + 10% off is 32.5% off, not 35%.</p>':''}`;
}''',
  steps=['Enter the original price and the discount.', 'Add an extra discount or tax if needed.', 'See the final price and how much you save.'],
  faq=[('How do I calculate a discount?', 'Multiply the price by (1 − discount ÷ 100). 25% off 120 is 120 × 0.75 = 90.'),
       ('Are two discounts added together?', 'No. Stacked discounts apply one after another: 25% then 10% off is 32.5% off in total.')]),

'tip-calculator': dict(
  icon='🧾', name='Tip & Split Bill Calculator', short='Tip',
  title='Tip Calculator – Split the Bill Between Friends, Free | PDFfoto',
  desc='Free tip calculator and bill splitter: add a tip percentage, split between any number of people and round up per person.',
  sub='Add a tip and split the bill evenly.',
  form=f'''<div class="row">{num("bill","Bill amount","86.40")}{num("tip","Tip (%)","15")}{num("ppl","People","3","1")}<label class="opt"><input type="checkbox" id="round"> Round up per person</label></div><div class="result" id="out"></div>''',
  js='''function calc(){
  const b=+$('bill').value, t=+$('tip').value||0, n=Math.max(1,parseInt($('ppl').value)||1); if(!(b>0)){$('out').innerHTML='';return;}
  let each=b*(1+t/100)/n; if($('round').checked) each=Math.ceil(each);
  $('out').innerHTML=`<p class="big">${fmt(each)} per person</p><div class="kv"><span>Tip</span><b>${fmt(b*t/100)}</b><span>Total with tip</span><b>${fmt(b*(1+t/100))}</b>${$('round').checked?`<span>Collected after rounding</span><b>${fmt(each*n)}</b>`:''}</div>`;
}''',
  steps=['Enter the bill and tip percentage.', 'Enter how many people are paying.', 'Each person’s share appears instantly.'],
  faq=[('How much should I tip?', 'Customs differ by country. In the US 15–20% is common at restaurants; in many countries a service charge is already included.'),
       ('How do I split a bill?', 'Add the tip to the bill, then divide by the number of people. Tick “Round up” to avoid coins.')]),

'hours-calculator': dict(
  icon='⏱️', name='Work Hours Calculator', short='Hours',
  title='Work Hours Calculator – Time Card with Breaks and Pay, Free | PDFfoto',
  desc='Free work hours calculator and time card: enter start and end times for each day, subtract breaks and get total hours and pay.',
  sub='A weekly time card: hours worked, minus breaks, with optional pay.',
  form='''<table class="tbl" id="tc"><tr><th>Day</th><th>Start</th><th>End</th><th>Break (min)</th><th>Hours</th></tr></table>
  <div class="row" style="margin-top:12px">''' + num("wage", "Hourly pay (optional)", "") + '''</div><div class="result" id="out"></div>''',
  js='''const DAYS=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
if(!$('d0s')) $('tc').insertAdjacentHTML('beforeend',DAYS.map((d,i)=>`<tr><td>${d}</td><td><input type="time" id="d${i}s" ${i<5?'value="09:00"':''}></td><td><input type="time" id="d${i}e" ${i<5?'value="17:30"':''}></td><td><input type="number" id="d${i}b" value="${i<5?30:0}" min="0" style="width:70px"></td><td id="d${i}h"></td></tr>`).join(''));
function calc(){
  let tot=0;
  DAYS.forEach((_,i)=>{const s=$(`d${i}s`).value, e=$(`d${i}e`).value; let h=0;
    if(s&&e){const [a,b]=s.split(':').map(Number),[c,d]=e.split(':').map(Number); let m=(c*60+d)-(a*60+b); if(m<0)m+=1440; m-=(+$(`d${i}b`).value||0); h=Math.max(0,m)/60;}
    $(`d${i}h`).textContent=h?`${Math.floor(h)}h ${Math.round((h%1)*60)}m`:''; tot+=h;});
  const w=+$('wage').value;
  $('out').innerHTML=`<p class="big">${Math.floor(tot)}h ${Math.round((tot%1)*60)}m</p><div class="kv"><span>Decimal hours</span><b>${tot.toFixed(2)}</b>${w?`<span>Pay</span><b>${fmt(tot*w)}</b>`:''}</div>`;
}''',
  steps=['Enter start and end times for each day you worked.', 'Enter unpaid break minutes.', 'Read the weekly total in hours and minutes, decimal hours and pay.'],
  faq=[('How do I calculate hours worked?', 'Subtract the start time from the end time, then subtract unpaid breaks. 9:00 to 17:30 with a 30-minute break is 8 hours.'),
       ('Does it handle night shifts?', 'Yes. If the end time is earlier than the start time, the shift is treated as ending the next day.')]),
}

ORDER = list(CALCS)


def manifest(slug, C):
    return {'id': f'/calc/{slug}', 'name': f'{C["name"]} – {BRAND}', 'short_name': C['short'],
            'start_url': f'{slug}.html?source=pwa', 'scope': './', 'display': 'standalone',
            'background_color': '#f7f8fb', 'theme_color': '#4f46e5',
            'icons': [{'src': '../icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
                      {'src': '../icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any maskable'}]}


def head(title, desc, canon, ld, mani):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<base href="../">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="manifest" href="{mani}">
<meta name="theme-color" content="#4f46e5">
<link rel="stylesheet" href="assets/style.css">
<!-- ADSENSE: paste your AdSense <script> here after approval -->
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>'''


def others(cur):
    return ' · '.join(f'<a href="calc/{s}.html">{CALCS[s]["name"]}</a>' for s in ORDER if s != cur)


def page(slug, C):
    ld = [{'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in C['faq']]},
          {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': C['name'], 'url': f'{SITE}/calc/{slug}.html', 'applicationCategory': 'UtilitiesApplication',
           'operatingSystem': 'Any (web browser); installable on Windows, macOS, ChromeOS, Android and iOS', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}}]
    nav = NAV.replace('⬇ Install app', '⬇ Install calculator')
    steps = ''.join(f'<li>{s}</li>' for s in C['steps'])
    faq = ''.join(f'<h3>{q}</h3><p>{a}</p>' for q, a in C['faq'])
    return head(C['title'], C['desc'], f'{SITE}/calc/{slug}.html', ld, f'calc/{slug}.webmanifest') + f'''
<body>
{nav}
<main>
  <p class="center"><span class="badge">🧮 Free · works offline · install it as an app</span></p>
  <h1>{C['name']}</h1>
  <p class="sub">{C['sub']}</p>
  <div class="panel calc" id="calc">
    {C['form']}
  </div>
  <div class="install-card" data-install hidden>
    <div><b>💻 Put this calculator on your computer or phone</b><br><span>Opens in its own window like an app, works offline, free.</span></div>
    <button class="btn small" type="button">⬇ Install {C['short']} calculator</button>
  </div>
  <div class="ad-slot"><!-- ADSENSE ad unit --> Ad</div>
  <section class="content">
    <h2>How to use the {C['name'].lower()}</h2>
    <ol>{steps}</ol>
    <h2>FAQ</h2>{faq}
    <h2>More free calculators</h2><p>{others(slug)}</p>
  </section>
</main>
{FOOT}
<script type="module">
import {{ track }} from './assets/common.js';
const $ = id => document.getElementById(id);
const fmt = x => (Math.round(x * 100) / 100).toLocaleString(undefined, {{ maximumFractionDigits: 2 }});
const KEY = 'calc:{slug}';
{C['js']}
try {{ const saved = JSON.parse(localStorage.getItem(KEY) || '{{}}'); for (const [k, v] of Object.entries(saved)) {{ const el = $(k); if (el) el.type === 'checkbox' ? el.checked = v : el.value = v; }} }} catch {{}}
let used = false;
function run() {{
  calc();
  try {{ const s = {{}}; document.querySelectorAll('#calc input, #calc select').forEach(el => {{ if (el.id) s[el.id] = el.type === 'checkbox' ? el.checked : el.value; }}); localStorage.setItem(KEY, JSON.stringify(s)); }} catch {{}}
}}
$('calc').addEventListener('input', () => {{ run(); if (!used) {{ used = true; track('calculator', {{ name: '{slug}' }}); }} }});
$('calc').addEventListener('change', run);
run();
</script>
</body>
</html>
'''


def index():
    cards = ''.join(f'<a class="card" href="calc/{s}.html"><div class="ic">{C["icon"]}</div><h3>{C["name"]}</h3><p>{e(C["sub"])}</p></a>' for s, C in CALCS.items())
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': f'Free online calculators – {BRAND}', 'url': f'{SITE}/calc/'}
    return head(f'Free Online Calculators – Percentage, Age, Loan, BMI, Dates | {BRAND}',
                'Free, simple calculators you can install as apps: percentage, age, days between dates, BMI, loan and mortgage, compound interest, discount, tip and work hours.',
                f'{SITE}/calc/', ld, 'manifest.json') + f'''
<body>
{NAV}
<main>
  <p class="center"><span class="badge">🧮 Free · no sign-up · works offline</span></p>
  <h1>Free online calculators</h1>
  <p class="sub">Quick answers for everyday numbers. Open one and install it to keep it on your computer or phone.</p>
  <div class="grid">{cards}</div>
  <div class="ad-slot"><!-- ADSENSE ad unit --> Ad</div>
</main>
{FOOT}
<script type="module">import './assets/common.js';</script>
</body>
</html>
'''


for slug, C in CALCS.items():
    (OUT / f'{slug}.html').write_text(page(slug, C))
    (OUT / f'{slug}.webmanifest').write_text(json.dumps(manifest(slug, C), ensure_ascii=False, indent=1))
(OUT / 'index.html').write_text(index())
print('calculators:', len(CALCS))
