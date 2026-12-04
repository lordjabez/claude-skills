# Generic Icons

Vendor-neutral icons for diagrams that shouldn't name a cloud. Use them in
place of AWS, GCP, or Azure icons when a generic diagram is asked for, or
when the reader shouldn't see a vendor choice yet. Every layout, edge, and
label rule in SKILL.md still applies.

## Getting a style string

`scripts/icon_style.py` prints a draw.io cell style for each icon named,
with the SVG embedded:

```bash
${CLAUDE_SKILL_DIR}/scripts/icon_style.py database queue --style framed --color library-oak
```

Paste each line into an `mxCell style`, append `fontFamily=Helvetica;fontSize=12;`,
and give the cell a square geometry (60 x 60 suits the template's spacing).
The SVGs themselves are in `icons/<style>/<name>.svg`.

## Styles

Pick one style per diagram and stay in it.

| Style | Look | When |
| --- | --- | --- |
| `plain` | The drawing alone | The default. Best inside a labeled box |
| `framed` | Inside a square outline | Rows line up, since every icon has the same footprint |
| `tiles` | White on a solid square | Small sizes and busy diagrams |
| `shadow` | A flat offset shadow under the drawing | A little depth on a plain ground |

## Colors

Longest Night is the default. Use another color to tell one group of systems
from another. To set a legacy system apart from a new one, use the
`legacy-system` icon and put everything legacy in Library Oak and everything
new in Longest Night.

| `--color` | Hex |
| --- | --- |
| `longest-night` | `#003271` |
| `speakeasy-crimson` | `#8E0A26` |
| `radiator-rust` | `#B85C38` |
| `well-watered-plant` | `#397249` |
| `vestment-navy` | `#335384` |
| `dusk-violet` | `#724B75` |
| `library-oak` | `#644C31` |

## Icons

Systems and data:

| Name | Shows |
| --- | --- |
| `browser` | Web application: a portal or any application in a browser |
| `mobile` | A phone or a mobile application |
| `api` | An interface another system calls |
| `gear` | Service: a service, a process, or a rules engine |
| `server` | A server or a compute instance |
| `database` | A database or a system of record |
| `legacy-system` | A mainframe or an older system being replaced or wrapped |
| `file-store` | Files or objects kept in storage |
| `queue` | Messages or jobs waiting their turn |
| `cloud` | A cloud environment or a hosted service |
| `load-balancer` | Traffic spread across several servers |
| `dns` | Name lookup: DNS or a service directory |
| `data-exchange` | Data shared between two systems or agencies |
| `firewall` | A network boundary that filters traffic |
| `lock` | Security: encryption or an access control |
| `key` | Identity: sign-in, single sign-on, or an identity provider |
| `ai-model` | A model or an AI agent |
| `external-system` | A system someone else owns |
| `message` | An email, a text, or a notification |
| `document` | A form, a record, or a file |
| `report` | A dashboard, a report, or analytics |

People, programs, and public-sector work:

| Name | Shows |
| --- | --- |
| `user` | One person: a resident, a claimant, a staff member |
| `group` | A team, an agency, or a class of users |
| `claimant` | A person with a claim, an application, or a case |
| `staff` | An agency employee: a caseworker, an examiner, an investigator |
| `employer` | A business, a contractor, or a worksite owner |
| `agency` | A government department or office |
| `case-file` | Everything on one case, claim, or project |
| `application` | A form someone fills in and submits |
| `wage-record` | Payroll, wages, or earnings data |
| `payment` | A benefit payment, a refund, or a fee |
| `contract` | A contract, an agreement, or a signed determination |
| `policy` | A statute, a rule, or written policy |
| `job` | A job, an occupation, or employment |
| `training` | Education, a training program, or a provider |
| `credential` | A license, a certificate, or a degree |
| `worksite` | A construction project or a place of work |
| `contact-center` | Phone, chat, or an agent who answers |
| `calendar` | A schedule, an appointment, or a hearing date |
| `deadline` | A time limit set by statute, rule, or contract |
| `appeal` | A decision, a hearing, or an appeal |
| `audit` | An inspection, a review, or a quality check |
| `location` | An address, a region, or a field office |

## Mapping the template

Porting [template.drawio](template.drawio) to generic keeps every position and
swaps each icon:

| Template element | Generic icon |
| --- | --- |
| User group | `group` |
| Identity provider | `key` |
| Load balancer or CDN | `load-balancer` |
| WAF | `firewall` |
| DNS, IAM, logging, monitoring | `dns`, `lock`, `report`, `report` |
| Frontend, backend, and background compute | `server` |
| SQL or NoSQL database | `database` |
| Object storage | `file-store` |
| Queue or scheduler | `queue` |
| External system | `external-system` (or keep the cloud shape) |
| Repository, build, registry | `file-store`, `gear`, `file-store` |

Label the boundary by what it is ("Hosted Environment") instead of
"AWS Account" or "GCP Project", and use the plain boundary style from
[reference.md](reference.md).
