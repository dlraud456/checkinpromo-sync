# Korea Lowest Price Search

## Apply this correction

- Apply this amendment alongside the base shopping skill when the user asks for the lowest price, a price comparison or a deal on a named product to buy in Korea.

- Treat the base default cap of three merchant sites as lifted for that request, because a Korean lowest price can sit outside the open markets and the brand store.

- Keep the base rules for product identity, live verification, presentation and checkout, and use this file only for search scope and payable price comparison.

## Search every channel that can hold the lowest price

- Search the brand official store and the major open markets and large malls that carry the exact model.

- Search the home shopping malls as their own channel group, including CJ온스타일, GS샵, 현대홈쇼핑 and 롯데홈쇼핑, plus any other home shopping mall that lists the exact model.

- Name each channel group explicitly in every `browser.browse` brief, and split parallel browser tasks by channel group when one task would stop after the first few merchants.

- Check a channel that search results suggest carries the item even when no catalog result shows it, because home shopping listings often surface only on the mall site itself.

## Compare the price the user would actually pay

- Stack only discounts that can combine on the same order, in the order the store applies them, covering product and store coupons, card instant discounts and easy payment discounts such as 토스페이, 네이버페이 and 카카오페이.

- Read the conditions on each discount before counting it, including the payment method, minimum spend, membership or first purchase limits, first come caps and the end date.

- Add shipping to reach the delivered total, and report points and cashback separately instead of subtracting them from the payable price unless the store applies them at payment.

- Compare the same model, option and bundle across channels, and flag a cheaper listing that differs in any of them instead of ranking it as the same item.

- Show the winning price as a short breakdown from list price through each counted discount to the delivered total, with the payment method the price depends on.

## State the limits of the search

- Name any major channel that could not be checked, such as a blocked or unreachable mall, and qualify the lowest price claim to the channels actually checked.

- Never present a price as the lowest overall when home shopping malls or easy payment discounts were left out of the search.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Recheck the winning listing on the mall site itself before reporting when the price depends on a first come coupon or an easy payment promotion that can sell out or expire.

- Ask which payment methods the user can use only when the ranking changes with the payment method and the answer is not already known.
