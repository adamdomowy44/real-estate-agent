# Flags

> The flags plugin adds over 300 country, territory and organisation flags as CSS classes, for language switchers, address forms and phone number fields.

Display country flags with the Tabler flags plugin. Add a flag with two CSS classes and scale it with ready-made size modifiers.

Source: https://docs.tabler.io/ui/plugins/flags

---

## Installation

The flags are a plugin. Include `tabler-flags.css` or `tabler-flags.min.css` in your page to enable them.

You can also include the plugin via CDN:

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@tabler/core@1.7.5/dist/css/tabler-flags.min.css" />
```

## Flag

Add the `flag` class to an element and a country class from the list below.

```html
<span class="flag flag-country-us"></span>
```

## Country flags

The country class is `flag-country-` followed by the two-letter ISO code, for example `.flag-country-ad` for Andorra. Flags of organisations and other flags without an ISO code use a slug instead, for example `.flag-country-african-union`. The full list is at the end of this page.

The flags come from [Tabler Flags](https://github.com/tabler/tabler-flags), which also ships them as SVG and PNG files and as React, Vue, Preact and Astro components. Every flag is drawn at a 5:4 ratio, so a row of flags lines up whatever the countries are.

```html
<span class="flag flag-country-tg"></span>
<span class="flag flag-country-br"></span>
<span class="flag flag-country-pt"></span>
```

## Flag sizes

Add a size class from `flag-xxs` to `flag-2xl` to scale the flag. The sizes are the same as the [avatar](/ui/components/avatar) sizes, so a flag and an avatar in one list line up.

```html
<span class="flag flag-2xl flag-country-us"></span>
<span class="flag flag-xl flag-country-us"></span>
<span class="flag flag-lg flag-country-us"></span>
<span class="flag flag-md flag-country-us"></span>
<span class="flag flag-sm flag-country-us"></span>
<span class="flag flag-xs flag-country-us"></span>
<span class="flag flag-xxs flag-country-us"></span>
```

## Old flag codes

A few flags changed their code in Tabler 1.7, when the plugin moved to the Tabler Flags set. The old classes keep working as aliases, so nothing breaks, but they are deprecated and will be removed in 2.0. Switch to the new code when you touch the markup:

Old class|New class
---|---
`.flag-country-afrun`|`.flag-country-african-union`
`.flag-country-bq-bo`|`.flag-country-bq1`
`.flag-country-bq-sa`|`.flag-country-bq2`
`.flag-country-bq-se`|`.flag-country-bq3`
`.flag-country-kn-sk`|`.flag-country-kn`
`.flag-country-unasur`|`.flag-country-south-american-union`

## Flags list

All available flags, grouped by category:

### Countries

| Name | Code | CSS class |
| --- | --- | --- |
| Afghanistan | `af` | `.flag-country-af` |
| Albania | `al` | `.flag-country-al` |
| Algeria | `dz` | `.flag-country-dz` |
| Andorra | `ad` | `.flag-country-ad` |
| Angola | `ao` | `.flag-country-ao` |
| Antigua and Barbuda | `ag` | `.flag-country-ag` |
| Argentina | `ar` | `.flag-country-ar` |
| Armenia | `am` | `.flag-country-am` |
| Australia | `au` | `.flag-country-au` |
| Austria | `at` | `.flag-country-at` |
| Azerbaijan | `az` | `.flag-country-az` |
| Bahamas | `bs` | `.flag-country-bs` |
| Bahrain | `bh` | `.flag-country-bh` |
| Bangladesh | `bd` | `.flag-country-bd` |
| Barbados | `bb` | `.flag-country-bb` |
| Belarus | `by` | `.flag-country-by` |
| Belgium | `be` | `.flag-country-be` |
| Belize | `bz` | `.flag-country-bz` |
| Benin | `bj` | `.flag-country-bj` |
| Bhutan | `bt` | `.flag-country-bt` |
| Bolivia | `bo` | `.flag-country-bo` |
| Bosnia and Herzegovina | `ba` | `.flag-country-ba` |
| Botswana | `bw` | `.flag-country-bw` |
| Brazil | `br` | `.flag-country-br` |
| Brunei | `bn` | `.flag-country-bn` |
| Bulgaria | `bg` | `.flag-country-bg` |
| Burkina Faso | `bf` | `.flag-country-bf` |
| Burundi | `bi` | `.flag-country-bi` |
| Cambodia | `kh` | `.flag-country-kh` |
| Cameroon | `cm` | `.flag-country-cm` |
| Canada | `ca` | `.flag-country-ca` |
| Cape Verde | `cv` | `.flag-country-cv` |
| Central African Republic | `cf` | `.flag-country-cf` |
| Chad | `td` | `.flag-country-td` |
| Chile | `cl` | `.flag-country-cl` |
| China | `cn` | `.flag-country-cn` |
| Colombia | `co` | `.flag-country-co` |
| Comoros | `km` | `.flag-country-km` |
| Costa Rica | `cr` | `.flag-country-cr` |
| Croatia | `hr` | `.flag-country-hr` |
| Cuba | `cu` | `.flag-country-cu` |
| Cyprus | `cy` | `.flag-country-cy` |
| Czechia | `cz` | `.flag-country-cz` |
| Democratic Republic of the Congo | `cd` | `.flag-country-cd` |
| Denmark | `dk` | `.flag-country-dk` |
| Djibouti | `dj` | `.flag-country-dj` |
| Dominica | `dm` | `.flag-country-dm` |
| Dominican Republic | `do` | `.flag-country-do` |
| East Timor | `tl` | `.flag-country-tl` |
| Ecuador | `ec` | `.flag-country-ec` |
| Egypt | `eg` | `.flag-country-eg` |
| El Salvador | `sv` | `.flag-country-sv` |
| Equatorial Guinea | `gq` | `.flag-country-gq` |
| Eritrea | `er` | `.flag-country-er` |
| Estonia | `ee` | `.flag-country-ee` |
| Eswatini | `sz` | `.flag-country-sz` |
| Ethiopia | `et` | `.flag-country-et` |
| Fiji | `fj` | `.flag-country-fj` |
| Finland | `fi` | `.flag-country-fi` |
| France | `fr` | `.flag-country-fr` |
| Gabon | `ga` | `.flag-country-ga` |
| Gambia | `gm` | `.flag-country-gm` |
| Georgia | `ge` | `.flag-country-ge` |
| Germany | `de` | `.flag-country-de` |
| Ghana | `gh` | `.flag-country-gh` |
| Greece | `gr` | `.flag-country-gr` |
| Grenada | `gd` | `.flag-country-gd` |
| Guatemala | `gt` | `.flag-country-gt` |
| Guinea | `gn` | `.flag-country-gn` |
| Guinea-Bissau | `gw` | `.flag-country-gw` |
| Guyana | `gy` | `.flag-country-gy` |
| Haiti | `ht` | `.flag-country-ht` |
| Honduras | `hn` | `.flag-country-hn` |
| Hungary | `hu` | `.flag-country-hu` |
| Iceland | `is` | `.flag-country-is` |
| India | `in` | `.flag-country-in` |
| Indonesia | `id` | `.flag-country-id` |
| Iran | `ir` | `.flag-country-ir` |
| Iraq | `iq` | `.flag-country-iq` |
| Ireland | `ie` | `.flag-country-ie` |
| Israel | `il` | `.flag-country-il` |
| Italy | `it` | `.flag-country-it` |
| Ivory Coast | `ci` | `.flag-country-ci` |
| Jamaica | `jm` | `.flag-country-jm` |
| Japan | `jp` | `.flag-country-jp` |
| Jordan | `jo` | `.flag-country-jo` |
| Kazakhstan | `kz` | `.flag-country-kz` |
| Kenya | `ke` | `.flag-country-ke` |
| Kiribati | `ki` | `.flag-country-ki` |
| Kosovo | `xk` | `.flag-country-xk` |
| Kuwait | `kw` | `.flag-country-kw` |
| Kyrgyzstan | `kg` | `.flag-country-kg` |
| Laos | `la` | `.flag-country-la` |
| Latvia | `lv` | `.flag-country-lv` |
| Lebanon | `lb` | `.flag-country-lb` |
| Lesotho | `ls` | `.flag-country-ls` |
| Liberia | `lr` | `.flag-country-lr` |
| Libya | `ly` | `.flag-country-ly` |
| Liechtenstein | `li` | `.flag-country-li` |
| Lithuania | `lt` | `.flag-country-lt` |
| Luxembourg | `lu` | `.flag-country-lu` |
| Madagascar | `mg` | `.flag-country-mg` |
| Malawi | `mw` | `.flag-country-mw` |
| Malaysia | `my` | `.flag-country-my` |
| Maldives | `mv` | `.flag-country-mv` |
| Mali | `ml` | `.flag-country-ml` |
| Malta | `mt` | `.flag-country-mt` |
| Marshall Islands | `mh` | `.flag-country-mh` |
| Mauritania | `mr` | `.flag-country-mr` |
| Mauritius | `mu` | `.flag-country-mu` |
| Mexico | `mx` | `.flag-country-mx` |
| Micronesia | `fm` | `.flag-country-fm` |
| Moldova | `md` | `.flag-country-md` |
| Monaco | `mc` | `.flag-country-mc` |
| Mongolia | `mn` | `.flag-country-mn` |
| Montenegro | `me` | `.flag-country-me` |
| Morocco | `ma` | `.flag-country-ma` |
| Mozambique | `mz` | `.flag-country-mz` |
| Myanmar | `mm` | `.flag-country-mm` |
| Namibia | `na` | `.flag-country-na` |
| Nauru | `nr` | `.flag-country-nr` |
| Nepal | `np` | `.flag-country-np` |
| Netherlands | `nl` | `.flag-country-nl` |
| New Zealand | `nz` | `.flag-country-nz` |
| Nicaragua | `ni` | `.flag-country-ni` |
| Niger | `ne` | `.flag-country-ne` |
| Nigeria | `ng` | `.flag-country-ng` |
| North Korea | `kp` | `.flag-country-kp` |
| North Macedonia | `mk` | `.flag-country-mk` |
| Norway | `no` | `.flag-country-no` |
| Oman | `om` | `.flag-country-om` |
| Pakistan | `pk` | `.flag-country-pk` |
| Palau | `pw` | `.flag-country-pw` |
| Panama | `pa` | `.flag-country-pa` |
| Papua New Guinea | `pg` | `.flag-country-pg` |
| Paraguay | `py` | `.flag-country-py` |
| Peru | `pe` | `.flag-country-pe` |
| Philippines | `ph` | `.flag-country-ph` |
| Poland | `pl` | `.flag-country-pl` |
| Portugal | `pt` | `.flag-country-pt` |
| Qatar | `qa` | `.flag-country-qa` |
| Republic of the Congo | `cg` | `.flag-country-cg` |
| Romania | `ro` | `.flag-country-ro` |
| Russia | `ru` | `.flag-country-ru` |
| Rwanda | `rw` | `.flag-country-rw` |
| Saint Kitts and Nevis | `kn` | `.flag-country-kn` |
| Saint Lucia | `lc` | `.flag-country-lc` |
| Saint Vincent and the Grenadines | `vc` | `.flag-country-vc` |
| Samoa | `ws` | `.flag-country-ws` |
| San Marino | `sm` | `.flag-country-sm` |
| São Tomé and Príncipe | `st` | `.flag-country-st` |
| Saudi Arabia | `sa` | `.flag-country-sa` |
| Senegal | `sn` | `.flag-country-sn` |
| Serbia | `rs` | `.flag-country-rs` |
| Seychelles | `sc` | `.flag-country-sc` |
| Sierra Leone | `sl` | `.flag-country-sl` |
| Singapore | `sg` | `.flag-country-sg` |
| Slovakia | `sk` | `.flag-country-sk` |
| Slovenia | `si` | `.flag-country-si` |
| Somalia | `so` | `.flag-country-so` |
| South Africa | `za` | `.flag-country-za` |
| South Korea | `kr` | `.flag-country-kr` |
| South Sudan | `ss` | `.flag-country-ss` |
| Spain | `es` | `.flag-country-es` |
| Sri Lanka | `lk` | `.flag-country-lk` |
| State of Palestine | `ps` | `.flag-country-ps` |
| Sudan | `sd` | `.flag-country-sd` |
| Suriname | `sr` | `.flag-country-sr` |
| Sweden | `se` | `.flag-country-se` |
| Switzerland | `ch` | `.flag-country-ch` |
| Syria | `sy` | `.flag-country-sy` |
| Tajikistan | `tj` | `.flag-country-tj` |
| Tanzania | `tz` | `.flag-country-tz` |
| Thailand | `th` | `.flag-country-th` |
| Togo | `tg` | `.flag-country-tg` |
| Tonga | `to` | `.flag-country-to` |
| Trinidad and Tobago | `tt` | `.flag-country-tt` |
| Tunisia | `tn` | `.flag-country-tn` |
| Turkey | `tr` | `.flag-country-tr` |
| Turkmenistan | `tm` | `.flag-country-tm` |
| Tuvalu | `tv` | `.flag-country-tv` |
| Uganda | `ug` | `.flag-country-ug` |
| Ukraine | `ua` | `.flag-country-ua` |
| United Arab Emirates | `ae` | `.flag-country-ae` |
| United Kingdom | `gb` | `.flag-country-gb` |
| United States | `us` | `.flag-country-us` |
| Uruguay | `uy` | `.flag-country-uy` |
| Uzbekistan | `uz` | `.flag-country-uz` |
| Vanuatu | `vu` | `.flag-country-vu` |
| Vatican | `va` | `.flag-country-va` |
| Venezuela | `ve` | `.flag-country-ve` |
| Vietnam | `vn` | `.flag-country-vn` |
| Yemen | `ye` | `.flag-country-ye` |
| Zambia | `zm` | `.flag-country-zm` |
| Zimbabwe | `zw` | `.flag-country-zw` |

### Territories

| Name | Code | CSS class |
| --- | --- | --- |
| Abkhazia | `abkhazia` | `.flag-country-abkhazia` |
| Åland Islands | `ax` | `.flag-country-ax` |
| American Samoa | `as` | `.flag-country-as` |
| Anguilla | `ai` | `.flag-country-ai` |
| Antarctica | `aq` | `.flag-country-aq` |
| Aruba | `aw` | `.flag-country-aw` |
| Ascension Island | `sh-ac` | `.flag-country-sh-ac` |
| Basque Country | `es-pv` | `.flag-country-es-pv` |
| Bermuda | `bm` | `.flag-country-bm` |
| Bonaire | `bq1` | `.flag-country-bq1` |
| Bouvet Island | `bv` | `.flag-country-bv` |
| British Indian Ocean Territory | `io` | `.flag-country-io` |
| British Virgin Islands | `vg` | `.flag-country-vg` |
| Cabinda | `cabinda` | `.flag-country-cabinda` |
| Canary Islands | `ic` | `.flag-country-ic` |
| Caribbean Netherlands | `bq` | `.flag-country-bq` |
| Catalonia | `es-ct` | `.flag-country-es-ct` |
| Cayman Islands | `ky` | `.flag-country-ky` |
| Chechnya | `chechnya` | `.flag-country-chechnya` |
| Christmas Island | `cx` | `.flag-country-cx` |
| Cocos (Keeling) Islands | `cc` | `.flag-country-cc` |
| Cook Islands | `ck` | `.flag-country-ck` |
| Curaçao | `cw` | `.flag-country-cw` |
| Diego Garcia | `dg` | `.flag-country-dg` |
| England | `gb-eng` | `.flag-country-gb-eng` |
| Falkland Islands | `fk` | `.flag-country-fk` |
| Faroe Islands | `fo` | `.flag-country-fo` |
| French Guiana | `gf` | `.flag-country-gf` |
| French Polynesia | `pf` | `.flag-country-pf` |
| French Southern Territories | `tf` | `.flag-country-tf` |
| Galicia | `es-ga` | `.flag-country-es-ga` |
| Gibraltar | `gi` | `.flag-country-gi` |
| Greenland | `gl` | `.flag-country-gl` |
| Guadeloupe | `gp` | `.flag-country-gp` |
| Guam | `gu` | `.flag-country-gu` |
| Guernsey | `gg` | `.flag-country-gg` |
| Heard and McDonald Islands | `hm` | `.flag-country-hm` |
| Hong Kong | `hk` | `.flag-country-hk` |
| Isle of Man | `im` | `.flag-country-im` |
| Jersey | `je` | `.flag-country-je` |
| Jubaland | `jubaland` | `.flag-country-jubaland` |
| Kurdistan | `kurdistan` | `.flag-country-kurdistan` |
| Macau | `mo` | `.flag-country-mo` |
| Martinique | `mq` | `.flag-country-mq` |
| Mayotte | `yt` | `.flag-country-yt` |
| Montserrat | `ms` | `.flag-country-ms` |
| New Caledonia | `nc` | `.flag-country-nc` |
| Niue | `nu` | `.flag-country-nu` |
| Norfolk Island | `nf` | `.flag-country-nf` |
| Northern Cyprus | `northern-cyprus` | `.flag-country-northern-cyprus` |
| Northern Ireland | `gb-nir` | `.flag-country-gb-nir` |
| Northern Mariana Islands | `mp` | `.flag-country-mp` |
| Pitcairn Islands | `pn` | `.flag-country-pn` |
| Puerto Rico | `pr` | `.flag-country-pr` |
| Réunion | `re` | `.flag-country-re` |
| Saba | `bq2` | `.flag-country-bq2` |
| Saint Barthélemy | `bl` | `.flag-country-bl` |
| Saint Helena | `sh-hl` | `.flag-country-sh-hl` |
| Saint Helena, Ascension and Tristan da Cunha | `sh` | `.flag-country-sh` |
| Saint Martin | `mf` | `.flag-country-mf` |
| Saint Pierre and Miquelon | `pm` | `.flag-country-pm` |
| Scotland | `gb-sct` | `.flag-country-gb-sct` |
| Sealand | `sealand` | `.flag-country-sealand` |
| Sint Eustatius | `bq3` | `.flag-country-bq3` |
| Sint Maarten | `sx` | `.flag-country-sx` |
| Solomon Islands | `sb` | `.flag-country-sb` |
| Somaliland | `somaliland` | `.flag-country-somaliland` |
| South Georgia and the South Sandwich Islands | `gs` | `.flag-country-gs` |
| South Ossetia | `south-ossetia` | `.flag-country-south-ossetia` |
| Svalbard and Jan Mayen | `sj` | `.flag-country-sj` |
| Taiwan | `tw` | `.flag-country-tw` |
| Tatarstan | `tatarstan` | `.flag-country-tatarstan` |
| Tibet | `tibet` | `.flag-country-tibet` |
| Tokelau | `tk` | `.flag-country-tk` |
| Transnistria | `transnistria` | `.flag-country-transnistria` |
| Tristan da Cunha | `sh-ta` | `.flag-country-sh-ta` |
| Turks and Caicos Islands | `tc` | `.flag-country-tc` |
| United States Minor Outlying Islands | `um` | `.flag-country-um` |
| Virgin Islands | `vi` | `.flag-country-vi` |
| Wales | `gb-wls` | `.flag-country-gb-wls` |
| Wallis and Futuna | `wf` | `.flag-country-wf` |
| Western Sahara | `eh` | `.flag-country-eh` |

### Unions

| Name | Code | CSS class |
| --- | --- | --- |
| African Union | `african-union` | `.flag-country-african-union` |
| Arab League | `arab-league` | `.flag-country-arab-league` |
| ASEAN Union | `asean` | `.flag-country-asean` |
| Central European Free Trade Agreement | `cefta` | `.flag-country-cefta` |
| Commonwealth of Independent States | `commonwealth-of-independent-states` | `.flag-country-commonwealth-of-independent-states` |
| Commonwealth of Nations | `commonwealth-of-nations` | `.flag-country-commonwealth-of-nations` |
| East African Community | `eac` | `.flag-country-eac` |
| European Union | `eu` | `.flag-country-eu` |
| Mercosur | `mercosur` | `.flag-country-mercosur` |
| NATO | `nato` | `.flag-country-nato` |
| Nordic Council | `nordic-council` | `.flag-country-nordic-council` |
| Pacific Community | `pc` | `.flag-country-pc` |
| Pan-European Union | `paneuropean-union` | `.flag-country-paneuropean-union` |
| South American Union | `south-american-union` | `.flag-country-south-american-union` |
| Turkic States | `turkic-states` | `.flag-country-turkic-states` |
| United Nations | `un` | `.flag-country-un` |

### Other

| Name | Code | CSS class |
| --- | --- | --- |
| Chequered | `chequered` | `.flag-country-chequered` |
| Diver Down | `diver-down` | `.flag-country-diver-down` |
| Maltese Cross | `maltese-cross` | `.flag-country-maltese-cross` |
| Olympic | `olympic` | `.flag-country-olympic` |
| Paraolympic | `paraolympic` | `.flag-country-paraolympic` |
| Pirate | `pirate` | `.flag-country-pirate` |
| Rainbow | `rainbow` | `.flag-country-rainbow` |
| Red Crescent | `red-crescent` | `.flag-country-red-crescent` |
| Red Cross | `red-cross` | `.flag-country-red-cross` |
| Semaphore Signal | `semaphore-signal` | `.flag-country-semaphore-signal` |
| Unknown | `unknown` | `.flag-country-unknown` |

## Accessibility

- A flag is a picture, not a language and not a country name. Always put the name in text next to it, or in an `aria-label`.
- Many languages are spoken in more than one country, and many countries in more than one language. A flag on a language switcher is ambiguous - use the language name, written in that language.
- The flag element is decoration, so keep it out of the reading order with `aria-hidden="true"` when the name is already there.
- Do not use a flag as the only mark of a selected option.
