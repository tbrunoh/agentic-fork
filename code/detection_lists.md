# Frozen detection lists

Attached to the OSF preregistration 24/7 Agents and the African Web: The Agentic Exclusion Gap or the Social Leapfrog. These lists are fixed at registration and are not changed afterwards.

## Matching rules
- Host patterns match the request host from HTTP Archive crawl.requests, case insensitive, with a dot boundary: the host equals the pattern or ends with a dot followed by the pattern (paystack.co matches js.paystack.co; wave.com does not match microwave.com).
- URL patterns match the URL in an href, src or action attribute of the home page main document, case insensitive, with the same dot boundary on the host; where a path is given, the URL path must begin with it.
- Text patterns match the visible text of the home page main document, case insensitive, as whole phrases. Visible text is the HTML with script and style elements, comments and all tags removed.
- Script patterns match inside script elements of the home page main document, case sensitive.
- Own brand exclusion: an origin whose registrable domain matches a provider's host patterns is never counted as using that provider, and text patterns for mobile money brands are not counted on origins of the operator groups behind them (MTN, Orange, Safaricom, Vodacom, Airtel, Ethio Telecom).
- A provider is also detected when HTTP Archive reports a technology with the provider's name.
- Technology names are as HTTP Archive reports them.

## 1. Chat exits (Tier 2)
- URL patterns: host wa.me; host and path api.whatsapp.com/send; host and path web.whatsapp.com/send; any link with the scheme whatsapp://; host t.me; host telegram.me
- Technology: WhatsApp Business Chat, as HTTP Archive defines it
- Sensitivity only (not in the primary rule): hosts instagram.com, tiktok.com, facebook.com, m.me

## 2. Payment providers, rails and agent payability
A provider is agent payable if it accepts card payments on the merchant's checkout. A provider that offers both card and mobile money counts as agent payable. Where no URL pattern is listed, the provider is detected from request hosts only. Only providers in this table set transaction capability; payment on delivery and payment arranged in chat, defined below the table, are rails but do not. Each provider's rails are mapped to the five rails of the registration: card (wallets funded by cards count as card), mobile money (mobile wallets count as mobile money), bank transfer (UPI and Pix count as bank transfer), cash (payment on delivery or at an outlet) and payment arranged in chat. A provider absent from this table is not detected; the lists name the main providers of each market and do not claim to be complete.

| Provider | Host patterns | URL patterns | Rails | Agent payable |
|---|---|---|---|---|
| Stripe | stripe.com, stripe.network | js.stripe.com, checkout.stripe.com | card | yes |
| Adyen | adyen.com | none | card | yes |
| PayPal and Braintree | paypal.com, paypalobjects.com, braintreegateway.com, braintree-api.com | paypal.com/sdk | card | yes |
| Checkout.com | checkout.com | none | card | yes |
| Paystack | paystack.co, paystack.com | js.paystack.co, checkout.paystack.com | card, mobile money, bank transfer | yes |
| Flutterwave | flutterwave.com, ravepay.co | checkout.flutterwave.com | card, mobile money, bank transfer | yes |
| Interswitch | interswitchng.com, interswitchgroup.com | webpay.interswitchng.com | card, bank transfer | yes |
| PayFast | payfast.co.za, payfast.io | none | card, bank transfer | yes |
| Ozow | ozow.com | pay.ozow.com | card, bank transfer | yes |
| Yoco | yoco.com | js.yoco.com | card | yes |
| Peach Payments | peachpayments.com | none | card | yes |
| Paymob | paymob.com | accept.paymob.com | card, mobile money | yes |
| Fawry | fawry.com, atfawry.com | none | card, cash | yes |
| Hubtel | hubtel.com | none | card, mobile money | yes |
| Pesapal | pesapal.com | none | card, mobile money | yes |
| DPO | 3gdirectpay.com, dpogroup.com | none | card, mobile money | yes |
| M-Pesa (direct) | none | none; text patterns: lipa na m-pesa, m-pesa paybill, m-pesa till, m-pesa express | mobile money | no |
| MTN MoMo (direct) | momo.mtn.com | none; text patterns: mtn momo, mtn mobile money | mobile money | no |
| Wave | wave.com | none | mobile money | no |
| Orange Money | orange-money.com | none; text pattern: orange money | mobile money | no |
| Instamojo | instamojo.com | none | card, bank transfer | yes |
| Razorpay | razorpay.com | checkout.razorpay.com | card, bank transfer | yes |
| PayU | payu.in, payu.com, payubiz.in | secure.payu.in | card, bank transfer | yes |
| Cashfree | cashfree.com | sdk.cashfree.com | card, bank transfer | yes |
| Mercado Pago | mercadopago.com, mercadopago.com.br | sdk.mercadopago.com | card, bank transfer | yes |
| PagSeguro | pagseguro.uol.com.br, pagbank.com.br | none | card, bank transfer | yes |
| Pagar.me | pagar.me | none | card, bank transfer | yes |
| Cielo | cielo.com.br | none | card, bank transfer | yes |
| Stone | stone.com.br | none | card, bank transfer | yes |
| CCAvenue | ccavenue.com | none | card, bank transfer | yes |
| BillDesk | billdesk.com | none | card, bank transfer | yes |
| Paytm | paytm.com, paytm.in | none | card, bank transfer, mobile money | yes |
| PhonePe | phonepe.com | none | card, bank transfer | yes |
| Square | squareup.com, squarecdn.com | none | card | yes |
| Authorize.net | authorize.net | none | card | yes |
| CinetPay | cinetpay.com | none | card, mobile money | yes |
| PayDunya | paydunya.com | none | card, mobile money | yes |
| CMI | cmi.co.ma | none | card | yes |
| Chapa | chapa.co | none | card, mobile money, bank transfer | yes |
| Telebirr (direct) | none | none; text pattern: telebirr | mobile money | no |
| Remita | remita.net | none | card, bank transfer | yes |
| Monnify | monnify.com | none | card, bank transfer | yes |
| OPay | opayweb.com | none | card, bank transfer, mobile money | yes |
| Cellulant (Tingg) | cellulant.io, tingg.africa | none | card, mobile money | yes |
| iPay Africa | ipayafrica.com | none | card, mobile money | yes |
| Pix (direct) | none | none; text patterns: chave pix, pix copia e cola | bank transfer | no |
| UPI (direct) | none | any link with the scheme upi://pay | bank transfer | no |
| Shop Pay | shop.app | none | card | yes |
| Google Pay | pay.google.com | pay.google.com | card | yes |
| Apple Pay | applepay.cdn-apple.com | none; script pattern: ApplePaySession | card | yes |

Payment on delivery: text patterns cash on delivery, pay on delivery, paiement à la livraison, pagamento na entrega, or the equivalent Arabic phrase الدفع عند الاستلام. Rail: cash. Agent payable: no.

Payment arranged in chat: a chat exit on a commercial or service origin with no other detected rail. Rail: payment in chat. Agent payable: no.

Card networks only (Visa, Mastercard or American Express logos detected as technologies with no provider above) do not count as a rail.

## 3. Blocking bot management (Tier 0)
- Technologies: Akamai Bot Manager, DataDome, PerimeterX, Kasada
- Host patterns: datadome.co, captcha-delivery.com, perimeterx.net, px-cdn.net, px-cloud.net, kasada.io
- Recorded separately, never Tier 0: Cloudflare Bot Management, Imperva and its hosts incapsula.com and imperva.com (which HTTP Archive also classes as a CDN), reCAPTCHA, Cloudflare Turnstile, hCaptcha

## 4. AI user agents (robots.txt)
- User agent tokens for AI agent policy (Tier 0): ChatGPT-User, OAI-SearchBot, Claude-User, Claude-SearchBot, Claude-Agent, Meta-ExternalFetcher, Meta-WebIndexer, Google-Agent. Crawlers that serve classic search, such as Googlebot, are left out. Claude-Agent is documented as a token in the user agent of Anthropic's hosted browsers, with no statement on robots.txt.
- Training crawlers and training control tokens (AI training walls, reported outside the tiers): GPTBot, ClaudeBot, CCBot, Amazonbot, Bytespider, Meta-ExternalAgent; control tokens Google-Extended and Applebot-Extended
- Rules are read as RFC 9309 sets them: the most specific matching user agent group applies, groups naming the same user agent are merged, the longest matching rule wins, and Allow wins a tie. A group for User-agent: * applies to every user agent above that has no group of its own.

## 5. Platform managed walls
- Cloudflare: the lines between either marker pair, matched case insensitively: # BEGIN Cloudflare Managed content and # END Cloudflare Managed Content; or # BEGIN Cloudflare Bot Preference Sync and # END Cloudflare Bot Preference Sync. Cloudflare prepends the block to the owner's own file. Cloudflare writes this block from AI crawler settings chosen in its dashboard. A site wide disallow inside this block is platform managed; one outside it is written into the file directly. An AI training wall is platform managed when every site wide training disallow on the origin sits inside the block.
- No other platform that writes a marked block of AI rules was identified on the day of registration. AI lines that site builders write without markers count as written into the file.

## 6. Cart and checkout
- Technologies in HTTP Archive's Ecommerce category, including Cart Functionality, as HTTP Archive defines them
- schema.org potentialAction types BuyAction, OrderAction, ReserveAction
