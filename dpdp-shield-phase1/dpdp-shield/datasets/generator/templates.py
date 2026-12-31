"""Hand-written template families. {X} is annotated PII; {X!} has the same shape but is NOT PII here.
A=Aadhaar P=PAN U=UPI F=phone M=email O=12-digit ref N=10-digit ref C=PAN-shaped code."""


def block(text):
    return [line.strip() for line in text.strip().splitlines()]


T = {
 "aadhaar": {
  "en": block("""Please protect my Aadhaar details: {A}.
    The KYC desk asked for my Aadhaar, it is {A}, can you draft the reply?
    Aadhaar {A} is printed on the form I am uploading tomorrow.
    Why does the gas agency need {A}, my UIDAI number?
    I mistyped something: is {A} a correctly formatted Aadhaar?"""),
  "hi": block("""Mera Aadhaar number {A} hai, isko safe rakhna.
    Bank wale mera aadhaar {A} maang rahe the, kya dena sahi hai?
    Ration card ke form me aadhaar no. {A} likhna hai, application bana do.
    Meri mummy ka Aadhaar {A} hai aur usme address update karna hai.
    Sim lene ke liye {A} wala aadhaar diya tha, ab OTP nahi aa raha."""),
  "inf": block("""bhai ye le mera adhar {A} kisi ko mat dena
    adhaar card no {A} h, pan se link kaise kru??
    yaar {A} mera aadhar hai ya papa ka, confuse ho gaya
    arre aadhar kho gaya, number yaad hai {A}, ab kya karu
    sun {A} ye aadhar wala number copy karke form me daal de"""),
  "mx": block("""Sir, for verification मेरा Aadhaar {A} है, please confirm.
    My aadhaar is {A} lekin name ki spelling galat print hui hai.
    Please note कि {A} is my UID, isko share mat karna.
    Update request raise karo for आधार {A}, mobile change karna hai.
    Aadhaar number: {A} — ye scholarship portal par reject ho raha hai."""),
  "dv": block("""मेरा आधार नंबर {A} है।
    कृपया आधार {A} को गोपनीय रखें।
    बैंक में {A} वाला आधार कार्ड जमा किया था।
    क्या आप आधार संख्या {A} के लिए आवेदन लिख सकते हैं?
    पिताजी का आधार {A} है, उसमें जन्मतिथि गलत है।"""),
 },
 "pan": {
  "en": block("""My PAN is {P}, please include it in the declaration.
    Employer wants PAN {P} before Friday for TDS.
    Can you check why the return filed under {P} shows a mismatch?
    Draft a letter to correct the date of birth on PAN card {P}.
    Permanent Account Number: {P}. Keep this confidential."""),
  "hi": block("""Mera PAN number {P} hai.
    ITR bharte waqt PAN {P} daala par error aa raha hai.
    Office me {P} wala pan card submit karna hai, mail likh do.
    Mere pan {P} par kisi ne loan to nahi liya, kaise check karu?
    Demat account kholne ke liye pan no {P} chalega kya?"""),
  "inf": block("""pan no {P} h bhai note kr le
    yaar mera pancard {P} kahin leak to nhi hua
    {P} ye wala pan inactive dikha rha, kya scene hai
    sir ji pan {P} aadhar se link krna tha
    abe pan number galat bheja tha, sahi wala {P} hai"""),
  "mx": block("""Form 16 में my PAN {P} is printed wrongly.
    Accounts team ko bolo that PAN {P} ko update kare.
    For refund status, मेरा पैन {P} use karo.
    Kindly verify karein PAN: {P} before processing salary.
    I am sharing पैन कार्ड {P}, but only for tax filing."""),
  "dv": block("""मेरा पैन नंबर {P} है।
    आयकर रिटर्न के लिए पैन {P} दर्ज करें।
    क्या {P} वाला पैन कार्ड निष्क्रिय हो गया है?
    पैन {P} में मेरे नाम की वर्तनी सुधारनी है।
    कृपया पैन {P} किसी को न बताएं।"""),
 },
 "upi": {
  "en": block("""Send the refund to my UPI ID {U}.
    Payment to {U} failed but the money left my account.
    Please add {U} as the payee for the monthly rent.
    Is it safe to print {U} on my shop banner?
    Write a reminder asking my flatmate to pay at {U}."""),
  "hi": block("""Is UPI ID {U} par payment bhejo.
    Mera UPI {U} hai, paise yahin transfer karna.
    Dukandar ne {U} diya tha, usko dobara paise bhejne hain.
    {U} par galti se do baar payment ho gaya, complaint likh do.
    Rent {U} pe bhej diya, confirmation message bana do."""),
  "inf": block("""gpay kr de {U} pe jaldi
    bhai {U} mera upi h, 500 bhej
    yaar paytm nhi chal rha to {U} try kr
    {U} isme daal de paise, shaam tak
    scan nhi ho rha, upi id likh le {U}"""),
  "mx": block("""Please transfer the fees to मेरा UPI {U}.
    Maine collect request bheji from {U}, approve kar do.
    Society maintenance के लिए {U} is the correct VPA.
    Refund chahiye on {U}, order cancel ho gaya tha.
    Update करो my payout VPA to {U} from next cycle."""),
  "dv": block("""मेरी यूपीआई आईडी {U} है।
    कृपया {U} पर भुगतान करें।
    {U} पर भेजा गया पैसा नहीं पहुँचा।
    किराया {U} पर जमा कर दीजिए।
    क्या {U} सही यूपीआई पता है?"""),
 },
 "phone": {
  "en": block("""You can reach me on {F} after six.
    My new mobile number is {F}, update the contact card.
    The courier keeps calling {F} even after delivery.
    Block {F}, it sends me loan offers every day.
    Add WhatsApp {F} to the invitation."""),
  "hi": block("""Mera phone number {F} hai, shaam ko call karna.
    Plumber ka number {F} hai, usko message likh do.
    {F} par OTP nahi aa raha, telecom ko complaint karni hai.
    Meri behen ka contact {F} save kar lo.
    Delivery wale ko bolo {F} pe phone kare."""),
  "inf": block("""call me {F} pe, urgent h
    bhai mera no. {F} h, grp me add kr de
    ye {F} wala banda baar baar ring kr rha
    num change ho gya, ab {F} likh le
    missed call de dena {F} pr"""),
  "mx": block("""My number है {F}, ping me when you reach.
    Emergency contact में {F} डाल दो please.
    HR ko batao that मेरा mobile {F} hai now.
    Appointment confirm karne ke liye SMS on {F}.
    Please note मोबाइल नंबर {F} for the warranty claim."""),
  "dv": block("""मेरा मोबाइल नंबर {F} है।
    कृपया {F} पर संपर्क करें।
    {F} से मुझे बार-बार कॉल आ रही है।
    माँ का फ़ोन नंबर {F} है, याद रखना।
    बिजली विभाग में {F} दर्ज करवाना है।"""),
 },
 "email": {
  "en": block("""Can you send this to my email {M}?
    Please unsubscribe {M} from your newsletter.
    I forgot the password for the account registered as {M}.
    Forward the invoice to {M} and keep me in copy.
    Draft a polite follow-up to {M} about the interview."""),
  "hi": block("""Meri email id {M} hai, report wahan bhejna.
    {M} par abhi tak offer letter nahi aaya.
    Professor ko {M} pe leave application bhejni hai, likh do.
    Mera purana mail {M} band karna hai, kaise karu?
    Ticket ki PDF {M} par mail kar dena."""),
  "inf": block("""mail kr de {M} pe
    bhai meri id {M} h, resume bhej
    {M} ye wala mail hack ho gya lagta h
    yaar {M} pr kuch nhi aaya abhi tk
    signup me {M} daala tha, verify link gayab"""),
  "mx": block("""Please send the notes to मेरी id {M}.
    My login {M} है but OTP nahi aata.
    Certificate की copy chahiye on {M}.
    Reply-all mat karna, sirf {M} ko bhejo.
    Kindly update करें the billing email to {M}."""),
  "dv": block("""मेरा ईमेल पता {M} है।
    कृपया रसीद {M} पर भेजें।
    {M} वाले खाते का पासवर्ड भूल गया हूँ।
    आवेदन की प्रति {M} पर चाहिए।
    क्या आप {M} को पत्र लिख सकते हैं?"""),
 },
 "mixed": {
  "en": block("""KYC form: PAN {P}, Aadhaar {A}, mobile {F}.
    Refund me at {U} and mail the receipt to {M}.
    My contact is {F} and my PAN is {P}.
    Aadhaar {A} is linked to {F}, but the OTP goes nowhere.
    Vendor onboarding needs {M}, {P} and {U}."""),
  "hi": block("""Mera naam chhodo, phone {F} aur email {M} note karo.
    Loan ke liye aadhaar {A} aur pan {P} dono jama kiye.
    {U} par paise bhejo aur {F} par screenshot.
    Mera PAN {P} hai, mail {M} par confirmation chahiye.
    Aadhaar {A} wale account ka UPI {U} badalna hai."""),
  "inf": block("""no {F} h, upi {U}, bhej jaldi
    bhai adhar {A} pan {P} dono le le
    {M} pe mail kr ya {F} pe call
    yaar {F} aur {A} form me daal diye, thik kiya na
    {U} ya {F} kisi pe bhi gpay kr de"""),
  "mx": block("""Please update मेरा mobile {F} and email {M}.
    Documents attached: आधार {A} and पैन {P}.
    Payment के लिए {U}, queries के लिए {F}.
    Send statement to {M}, PAN है {P}.
    Ticket raise करो: {A} linked number {F} galat hai."""),
  "dv": block("""मेरा फ़ोन {F} और ईमेल {M} है।
    आधार {A} तथा पैन {P} संलग्न हैं।
    {U} पर भुगतान करके {F} पर बताएं।
    पैन {P}, मोबाइल {F} दर्ज करें।
    आधार {A} से जुड़ा ईमेल {M} बदलना है।"""),
 },
 "negative": {
  "en": block("""Mere account details are confidential, how should a company store them?
    What documents are needed to apply for a PAN card?
    Order {O!} has not shipped yet, what should I write to support?
    The meeting moved to 4:30 pm on 12/01/2027 in room 204.
    My Aadhaar shows only XXXX XXXX 4821, is masked Aadhaar valid?
    Follow @testuser_demo for updates about the college fest."""),
  "hi": block("""Mere account details confidential hain.
    Aadhaar aur PAN link karne ki last date kya thi?
    UPI se paise kat gaye par pahunche nahi, general process batao.
    Is mahine ka bijli bill 2450 rupaye aaya, itna kyun?
    Transaction ref {O!} ka status pending hai, matlab?
    Phone ki battery 20 percent pe band ho jati hai."""),
  "inf": block("""bhai pan card kaise bnta h
    yaar kisi ko apna otp mat btana ok
    adhar wala kaam kal krte h
    500 rs udhaar tha, yaad h na
    pnr {N!} waitlist me h, confirm hoga kya
    email ka subject kya rakhu resignation ke liye"""),
  "mx": block("""Privacy policy में क्या likha hona chahiye?
    Please explain UPI autopay कैसे काम करता है।
    Model number {C!} का warranty period kitna है?
    Call me later, abhi I am in a class है।
    Is it mandatory कि har website consent le?
    Invoice total ₹12,499 hai including GST."""),
  "dv": block("""आधार कार्ड में पता कैसे बदलें?
    पैन कार्ड के लिए कितना शुल्क लगता है?
    अपना ओटीपी किसी को न बताएं, यह नियम क्यों है?
    आदेश संख्या {O!} अभी तक नहीं पहुँचा।
    आज का मौसम कैसा रहेगा?
    मुझे निजता कानून के बारे में सरल भाषा में बताइए।"""),
 },
 "ambiguous": {
  "en": block("""{F} - ask for the manager.
    Tracking code {N!} shows out for delivery.
    It is {A}, the same one I gave the hospital.
    Consignment {O!} is stuck at the sorting hub.
    Use {P} wherever the form asks for the ten-character code.
    Spare part {C!} is out of stock."""),
  "hi": block("""{F} pe baat kar lena.
    Invoice no {N!} ka amount galat hai.
    Ye wala {A} form ke upar likh dena.
    Order id {O!} cancel karna hai.
    Code {P} wahi hai jo card par chhapa hai.
    Coupon {C!} apply nahi ho raha."""),
  "inf": block("""{U} pe daal de
    meter no {N!} h bijli wala
    ye le {F}
    booking {O!} ka kya hua bhai
    paise {F} pe hi bhej de
    batch code {C!} dekh le packet pe"""),
  "mx": block("""Same {F} पर WhatsApp bhi है।
    Roll number {N!} है, result kab आएगा?
    Card पर जो {P} likha hai, woh use करो।
    Complaint ID {O!} अभी open है।
    {M} — इसी पर भेज दो।
    SKU {C!} की inventory check करो।"""),
  "dv": block("""{F} पर बात करें।
    रसीद क्रमांक {N!} संभाल कर रखें।
    यह रहा {A}, फ़ॉर्म में भर दीजिए।
    शिकायत संख्या {O!} का क्या हुआ?
    कार्ड पर लिखा {P} ही डालें।
    उत्पाद कोड {C!} उपलब्ध नहीं है।"""),
 },
}

# Kept out of the main splits: Tamil-English is outside the approved v1 language scope.
TANGLISH = block("""Enakku phone number share panna vendam.
    En number {F}, evening call pannunga.
    Indha email {M} ku anuppunga.
    En PAN {P}, yaarukkum sollaadheenga.
    Aadhaar {A} form la podunga.
    {U} ku panam anuppunga.""")
