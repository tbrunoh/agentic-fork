"""Generate signals.sql from the frozen detection lists (osf.io/p6xet)."""
import re

# provider, host patterns, url patterns (host[/path]), text patterns, rails, payable, tech names
P = [
 ("Stripe", ["stripe.com", "stripe.network"], ["js.stripe.com", "checkout.stripe.com"], [], "card", True, ["stripe"]),
 ("Adyen", ["adyen.com"], [], [], "card", True, ["adyen"]),
 ("PayPal and Braintree", ["paypal.com", "paypalobjects.com", "braintreegateway.com", "braintree-api.com"], ["paypal.com/sdk"], [], "card", True, ["paypal", "braintree"]),
 ("Checkout.com", ["checkout.com"], [], [], "card", True, ["checkout.com"]),
 ("Paystack", ["paystack.co", "paystack.com"], ["js.paystack.co", "checkout.paystack.com"], [], "card,mobile money,bank transfer", True, ["paystack"]),
 ("Flutterwave", ["flutterwave.com", "ravepay.co"], ["checkout.flutterwave.com"], [], "card,mobile money,bank transfer", True, ["flutterwave"]),
 ("Interswitch", ["interswitchng.com", "interswitchgroup.com"], ["webpay.interswitchng.com"], [], "card,bank transfer", True, ["interswitch"]),
 ("PayFast", ["payfast.co.za", "payfast.io"], [], [], "card,bank transfer", True, ["payfast"]),
 ("Ozow", ["ozow.com"], ["pay.ozow.com"], [], "card,bank transfer", True, ["ozow"]),
 ("Yoco", ["yoco.com"], ["js.yoco.com"], [], "card", True, ["yoco"]),
 ("Peach Payments", ["peachpayments.com"], [], [], "card", True, ["peach payments"]),
 ("Paymob", ["paymob.com"], ["accept.paymob.com"], [], "card,mobile money", True, ["paymob"]),
 ("Fawry", ["fawry.com", "atfawry.com"], [], [], "card,cash", True, ["fawry"]),
 ("Hubtel", ["hubtel.com"], [], [], "card,mobile money", True, ["hubtel"]),
 ("Pesapal", ["pesapal.com"], [], [], "card,mobile money", True, ["pesapal"]),
 ("DPO", ["3gdirectpay.com", "dpogroup.com"], [], [], "card,mobile money", True, ["dpo"]),
 ("M-Pesa (direct)", [], [], ["lipa na m-pesa", "m-pesa paybill", "m-pesa till", "m-pesa express"], "mobile money", False, ["m-pesa"]),
 ("MTN MoMo (direct)", ["momo.mtn.com"], [], ["mtn momo", "mtn mobile money"], "mobile money", False, ["mtn momo"]),
 ("Wave", ["wave.com"], [], [], "mobile money", False, ["wave"]),
 ("Orange Money", ["orange-money.com"], [], ["orange money"], "mobile money", False, ["orange money"]),
 ("Instamojo", ["instamojo.com"], [], [], "card,bank transfer", True, ["instamojo"]),
 ("Razorpay", ["razorpay.com"], ["checkout.razorpay.com"], [], "card,bank transfer", True, ["razorpay"]),
 ("PayU", ["payu.in", "payu.com", "payubiz.in"], ["secure.payu.in"], [], "card,bank transfer", True, ["payu"]),
 ("Cashfree", ["cashfree.com"], ["sdk.cashfree.com"], [], "card,bank transfer", True, ["cashfree"]),
 ("Mercado Pago", ["mercadopago.com", "mercadopago.com.br"], ["sdk.mercadopago.com"], [], "card,bank transfer", True, ["mercado pago"]),
 ("PagSeguro", ["pagseguro.uol.com.br", "pagbank.com.br"], [], [], "card,bank transfer", True, ["pagseguro", "pagbank"]),
 ("Pagar.me", ["pagar.me"], [], [], "card,bank transfer", True, ["pagar.me"]),
 ("Cielo", ["cielo.com.br"], [], [], "card,bank transfer", True, ["cielo"]),
 ("Stone", ["stone.com.br"], [], [], "card,bank transfer", True, ["stone"]),
 ("CCAvenue", ["ccavenue.com"], [], [], "card,bank transfer", True, ["ccavenue"]),
 ("BillDesk", ["billdesk.com"], [], [], "card,bank transfer", True, ["billdesk"]),
 ("Paytm", ["paytm.com", "paytm.in"], [], [], "card,bank transfer,mobile money", True, ["paytm"]),
 ("PhonePe", ["phonepe.com"], [], [], "card,bank transfer", True, ["phonepe"]),
 ("Square", ["squareup.com", "squarecdn.com"], [], [], "card", True, ["square"]),
 ("Authorize.net", ["authorize.net"], [], [], "card", True, ["authorize.net"]),
 ("CinetPay", ["cinetpay.com"], [], [], "card,mobile money", True, ["cinetpay"]),
 ("PayDunya", ["paydunya.com"], [], [], "card,mobile money", True, ["paydunya"]),
 ("CMI", ["cmi.co.ma"], [], [], "card", True, ["cmi"]),
 ("Chapa", ["chapa.co"], [], [], "card,mobile money,bank transfer", True, ["chapa"]),
 ("Telebirr (direct)", [], [], ["telebirr"], "mobile money", False, ["telebirr"]),
 ("Remita", ["remita.net"], [], [], "card,bank transfer", True, ["remita"]),
 ("Monnify", ["monnify.com"], [], [], "card,bank transfer", True, ["monnify"]),
 ("OPay", ["opayweb.com"], [], [], "card,bank transfer,mobile money", True, ["opay"]),
 ("Cellulant (Tingg)", ["cellulant.io", "tingg.africa"], [], [], "card,mobile money", True, ["cellulant", "tingg"]),
 ("iPay Africa", ["ipayafrica.com"], [], [], "card,mobile money", True, ["ipay africa"]),
 ("Pix (direct)", [], [], ["chave pix", "pix copia e cola"], "bank transfer", False, ["pix"]),
 ("UPI (direct)", [], ["UPI"], [], "bank transfer", False, ["upi"]),
 ("Shop Pay", ["shop.app"], [], [], "card", True, ["shop pay"]),
 ("Google Pay", ["pay.google.com"], ["pay.google.com"], [], "card", True, ["google pay"]),
 ("Apple Pay", ["applepay.cdn-apple.com"], [], [], "card", True, ["apple pay"]),
]
MM_OPERATORS = r"(^|\.)(mtn|orange|safaricom|vodacom|airtel|ethiotelecom)[a-z]*\."
MM_TEXT = {"M-Pesa (direct)", "MTN MoMo (direct)", "Orange Money", "Telebirr (direct)"}
COD = ["cash on delivery", "pay on delivery", "paiement à la livraison", "pagamento na entrega", "الدفع عند الاستلام"]
LB = ("LocalBusiness,AnimalShelter,ArchiveOrganization,AutomotiveBusiness,AutoBodyShop,AutoDealer,AutoPartsStore,AutoRental,AutoRepair,AutoWash,"
      "GasStation,MotorcycleDealer,MotorcycleRepair,ChildCare,Dentist,DryCleaningOrLaundry,EmergencyService,FireStation,Hospital,PoliceStation,"
      "EmploymentAgency,EntertainmentBusiness,AdultEntertainment,AmusementPark,ArtGallery,Casino,ComedyClub,MovieTheater,NightClub,FinancialService,"
      "AccountingService,AutomatedTeller,BankOrCreditUnion,InsuranceAgency,FoodEstablishment,Bakery,BarOrPub,Brewery,CafeOrCoffeeShop,Distillery,"
      "FastFoodRestaurant,IceCreamShop,Restaurant,Winery,GovernmentOffice,PostOffice,HealthAndBeautyBusiness,BeautySalon,DaySpa,HairSalon,HealthClub,"
      "NailSalon,TattooParlor,HomeAndConstructionBusiness,Electrician,GeneralContractor,HVACBusiness,HousePainter,Locksmith,MovingCompany,Plumber,"
      "RoofingContractor,InternetCafe,LegalService,Attorney,Notary,Library,LodgingBusiness,BedAndBreakfast,Campground,Hostel,Hotel,Motel,Resort,"
      "SkiResort,VacationRental,MedicalBusiness,Audiology,CommunityHealth,Dermatology,DietNutrition,Emergency,Geriatric,Gynecologic,MedicalClinic,"
      "CovidTestingFacility,Midwifery,Nursing,Obstetric,Oncologic,Ophthalmology,Optician,Optometric,Otolaryngologic,Pediatric,Pharmacy,Physician,"
      "IndividualPhysician,PhysiciansOffice,Physiotherapy,PlasticSurgery,Podiatric,PrimaryCare,Psychiatric,PublicHealth,ProfessionalService,"
      "RadioStation,RealEstateAgent,RecyclingCenter,SelfStorage,ShoppingCenter,SportsActivityLocation,BowlingAlley,ExerciseGym,GolfCourse,"
      "PublicSwimmingPool,SportsClub,StadiumOrArena,TennisComplex,Store,BikeStore,BookStore,ClothingStore,ComputerStore,ConvenienceStore,"
      "DepartmentStore,ElectronicsStore,Florist,FurnitureStore,GardenStore,GroceryStore,HardwareStore,HobbyShop,HomeGoodsStore,JewelryStore,"
      "LiquorStore,MensClothingStore,MobilePhoneStore,MovieRentalStore,MusicStore,OfficeEquipmentStore,OutletStore,PawnShop,PetStore,ShoeStore,"
      "SportingGoodsStore,TireShop,ToyStore,WholesaleStore,TelevisionStation,TouristInformationCenter,TravelAgency").split(",")
COMMERCE = ["Product", "Offer", "Reservation", "Event", "Flight", "Service"] + LB


def hostrx(pats):
    return r"(^|\.)(" + "|".join(re.escape(h) for h in pats) + r")$"


def urlrx(pats):
    parts = []
    for u in pats:
        if u == "UPI":
            parts.append(r"upi://pay")
            continue
        host, _, path = u.partition("/")
        parts.append(r"(https?:)?//([a-z0-9-]+\.)*" + re.escape(host) + (r"/" + re.escape(path) if path else r"([/:?#\"' >]|$)"))
    return r"(?i)(href|src|action)\s*=\s*[\"']?\s*(" + "|".join(parts) + ")"


def textrx(pats):
    return r"(?i)(^|[^\p{L}\p{N}])(" + "|".join(re.escape(t) for t in pats) + r")($|[^\p{L}\p{N}])"


def q(s):
    return "r'" + s.replace("'", "\\'") + "'"


cases = []
for name, hosts, urls, texts, rails, pay, techs in P:
    cond = []
    if hosts:
        cond.append(f"EXISTS(SELECT 1 FROM UNNEST(h.hosts) x WHERE REGEXP_CONTAINS(LOWER(x), {q(hostrx(hosts))}))")
    if urls:
        cond.append(f"REGEXP_CONTAINS(b.body, {q(urlrx(urls))})")
    if texts:
        t = f"REGEXP_CONTAINS(b.vtext, {q(textrx(texts))})"
        if name in MM_TEXT:
            t = f"({t} AND NOT REGEXP_CONTAINS(NET.REG_DOMAIN(o.page), {q(MM_OPERATORS)}))"
        cond.append(t)
    cond.append("EXISTS(SELECT 1 FROM UNNEST(o.tech_names) tn WHERE tn IN (" + ",".join("'" + t + "'" for t in techs) + "))")
    if name == "Apple Pay":
        cond.append("REGEXP_CONTAINS(b.scripts, r'ApplePaySession')")
    own = f"NOT REGEXP_CONTAINS(LOWER(NET.REG_DOMAIN(o.page)), {q(hostrx(hosts))})" if hosts else "TRUE"
    cases.append(f"IF(({' OR '.join(cond)}) AND {own}, STRUCT('{name}' AS provider, '{rails}' AS rails, {str(pay).upper()} AS payable), NULL)")

sql = f"""CREATE OR REPLACE TABLE agentic_fork.signals_202611_mobile AS
WITH o AS (
  SELECT *, ARRAY(SELECT DISTINCT LOWER(t.technology) FROM UNNEST(technologies) t) AS tech_names FROM (SELECT page, ANY_VALUE(technologies) AS technologies, ANY_VALUE(structured_data) AS structured_data, ANY_VALUE(summary) AS summary
  FROM agentic_fork.pages_202611_mobile GROUP BY page)
),
b AS (
  SELECT page, body,
    REGEXP_REPLACE(REGEXP_REPLACE(body, r'(?is)<script.*?</script>|<style.*?</style>|<!--.*?-->', ' '), r'<[^>]+>', ' ') AS vtext,
    ARRAY_TO_STRING(REGEXP_EXTRACT_ALL(body, r'(?is)<script[^>]*>(.*?)</script>'), ' ') AS scripts
  FROM (SELECT page, ANY_VALUE(response_body) AS body FROM agentic_fork.html_202611_mobile GROUP BY page)
),
h AS (SELECT page, hosts FROM agentic_fork.hosts_202611_mobile),
types AS (
  SELECT page, ARRAY(SELECT DISTINCT ty FROM UNNEST(ARRAY_CONCAT(
      REGEXP_EXTRACT_ALL(TO_JSON_STRING(structured_data.structured_data.rendered.jsonld_scripts), r'@type\\\\?"\\s*:\\s*\\[?\\s*\\\\?"([A-Za-z]+)'),
      REGEXP_EXTRACT_ALL(TO_JSON_STRING(structured_data.structured_data.rendered.jsonld_scripts), r'@type\\\\?"\\s*:\\s*\\[[^\\]]*?\\\\?"([A-Za-z]+)\\\\?"\\s*\\]'),
      REGEXP_EXTRACT_ALL(TO_JSON_STRING(structured_data.structured_data.rendered.microdata_itemtypes), r'schema\\.org/([A-Za-z]+)'))) ty) AS types
  FROM o
)
SELECT o.page,
  b.page IS NOT NULL AS has_html,
  types.types AS schema_types,
  EXISTS(SELECT 1 FROM UNNEST(types.types) ty WHERE ty IN ({",".join("'" + t + "'" for t in COMMERCE)})) AS commerce_schema,
  EXISTS(SELECT 1 FROM UNNEST(types.types) ty WHERE ty IN ('BuyAction','OrderAction','ReserveAction')) AS schema_action,
  EXISTS(SELECT 1 FROM UNNEST(o.technologies) t, UNNEST(t.categories) c WHERE c = 'Ecommerce') AS cart_checkout,
  ARRAY(SELECT DISTINCT t.technology FROM UNNEST(o.technologies) t, UNNEST(t.categories) c WHERE c = 'CMS') AS cms,
  (REGEXP_CONTAINS(b.body, {q(urlrx(["wa.me", "t.me", "telegram.me", "api.whatsapp.com/send", "web.whatsapp.com/send"]))})
    OR REGEXP_CONTAINS(b.body, r'(?i)(href|src|action)\\s*=\\s*["\\']?\\s*whatsapp://')
    OR 'whatsapp business chat' IN UNNEST(o.tech_names)) AS chat_exit,
  REGEXP_CONTAINS(b.body, {q(urlrx(["instagram.com", "tiktok.com", "facebook.com", "m.me"]))}) AS social_exit,
  REGEXP_CONTAINS(b.vtext, {q(textrx(COD))}) AS pay_on_delivery,
  ARRAY(SELECT x FROM UNNEST([{",".join(cases)}]) x WHERE x IS NOT NULL) AS providers,
  (EXISTS(SELECT 1 FROM UNNEST(o.tech_names) tn WHERE tn IN ('akamai bot manager','datadome','perimeterx','kasada'))
    OR EXISTS(SELECT 1 FROM UNNEST(h.hosts) x WHERE REGEXP_CONTAINS(LOWER(x), {q(hostrx(["datadome.co", "captcha-delivery.com", "perimeterx.net", "px-cdn.net", "px-cloud.net", "kasada.io"]))}))) AS blocking_bot_mgmt,
  ARRAY(SELECT DISTINCT tn FROM UNNEST(o.tech_names) tn WHERE tn IN ('cloudflare bot management','imperva','recaptcha','cloudflare turnstile','hcaptcha')) AS other_bot_tech,
  EXISTS(SELECT 1 FROM UNNEST(h.hosts) x WHERE REGEXP_CONTAINS(LOWER(x), {q(hostrx(["incapsula.com", "imperva.com"]))})) AS imperva_host,
  SAFE_DIVIDE(SAFE_CAST(JSON_VALUE(o.summary, '$.bytesImg') AS FLOAT64), SAFE_CAST(JSON_VALUE(o.summary, '$.bytesHtml') AS FLOAT64)) AS img_html_ratio
FROM o LEFT JOIN b USING (page) LEFT JOIN h USING (page) LEFT JOIN types USING (page)
"""
open("signals.sql", "w").write(sql)
print(len(sql))
