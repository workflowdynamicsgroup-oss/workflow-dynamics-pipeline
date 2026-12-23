import re,sys;sys.path.insert(0,'/home/claude/work/new')
from lines import S
R=[("29 words","twenty-nine words"),("Never written code? twenty-nine","Never written code? Twenty-nine"),("$1.50","a dollar fifty"),("1,000","one thousand"),("5,000","five thousand"),("$499 plan","four hundred ninety-nine dollar plan"),("$20 a month","twenty dollars a month"),
("almost 400","almost four hundred"),("100 reviews","one hundred reviews"),("4.8","four point eight"),("34 seconds","thirty-four seconds"),("1 minute and 53 seconds","one minute and fifty-three seconds"),("used 67","used sixty-seven"),
("fewer than 100","fewer than one hundred"),("24 had a phone number, and 24","Twenty-four had a phone number, and twenty-four"),("Find 25","Find twenty-five"),("limit to 25","limit to twenty-five"),("asked for 25","asked for twenty-five"),("all 25","all twenty-five"),
("back with 12","back with twelve"),("used 12","used twelve"),("found 12","found twelve"),("3 things","three things"),("up 1 of","up one of"),("has 3 reviews","has three reviews"),("get 5","get five"),("Another 5 come next, and 2","Another five come next, and two"),("and 5.","and five."),("Spokane, WA","Spokane, Washington")]
out=[]
for s in S:
    l=s['line']
    for a,b in R: l=l.replace(a,b)
    l=l.strip('"'); assert not re.search(r'[\d$%]',l),l
    out.append(l)
open('/home/claude/work/new/narration.txt','w').write('\n\n'.join(out)+'\n')
print(len(out),sum(len(x.split()) for x in out)); print('\n'.join(x for x,s in zip(out,S) if re.search(r'\d',s['line'])))
