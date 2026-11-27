# Simultaneous constrained construction prototype

Unselected experiment, checkpoint 3387. This package does not repair an existing
route and is not called by the gym or production solver.

The existing guide-feature constructor fits one straight allocation per exact
rotation branch, prioritizing guide-site error before length, then checks hardware
and contact. A rejected selected allocation cannot exclude other allocations of
that same branch. This is distinct from choosing the correct signed fold branch;
solving the first deficiency does not establish the second.

For fixed fold angles, banks, radii and profile, endpoint position is affine in
nonnegative straight lengths. A fold's intrinsic shape is fixed and its translation
is affine too. Thus an explicitly chosen support-separation arrangement gives
linear constraints. The new kernel solves those supplied constraints together:

`minimize sum(straight lengths), subject to endpoint equations and clearance rows`.

Clearance faces participate in the active intersections. This includes optima
inside edges of the old closure-only allocation polyhedron, which post-filtering
its original vertices would miss. This is finite algebraic active-set enumeration,
not coordinate guesses or a stored route bank. It has at most seven coordinates
and an explicit active-set allowance. Numerical rank/residual gates are internal
robustness dependencies, not revised physical acceptance tolerances. `complete`
means completed enumeration for the supplied linear problem, not global route
optimality or a physical certificate. Interrupted minimization remains incomplete;
no checked vertex is not a proof of geometric infeasibility.

`support.py` derives whole-fold guidance from the existing analytical occupied
width/thickness projection. World-dependent outward-rounding margins prevent
claiming that its transported intervals are independent physical certificates.
The resulting geometry must undergo independent contact/hardware checks. The
separating axis is retained with each support to reject mismatched projections;
the two sides of a hardware exclusion are alternatives, not simultaneous rows.

Unfinished: straight-piece support constraints, legitimate adjacent material-cap
handling, principled separation-arrangement selection and signed bend branches,
end-to-end constructor integration, complete physical checking and fresh gym
validation. Fixed-fold allocation cannot reverse F4. No success on E is claimed.
No source of a retained failure is used as a production decision rule.

`DiagnosticClock` implements the November 18 CPU policy for this new prototype:
0.4 CPU seconds is a measured target; an overrun does not raise. A separate finite
wall deadline and caller memory/source/cancellation guards still stop work. Old
gym/recovery CPU-stop behavior has not been modified or silently monkey-patched.

Verification: `uv run pytest tests/test_ribbon_constrained_construction.py`, plus
Ruff lint/format and IDE inspections on this package and that test. Tests cover
length-optimal coupled inequalities at three scales, inconsistent dependent rows,
finite-work incompletion, geometric fold-support translations including zero
straight slots, and CPU-warning versus wall/host-stop behavior. These are
analytical mechanism checks, not independent complete-ribbon geometry coverage.
No native builds or new Fusion scene are part of checkpoint 3387.

## Checkpoint 3388: one retained E input, trunk-only geometry demonstration

The user authorized one diagnostic on the existing isolated Git branch. Added
`envelopes.py` to declare whole-fold and two-cap straight-prism support alternatives
against both connectors and nonneighbor logical material parts. All constraints
are prepared before allocation, with intrinsic-frame support axes. Immediate
neighbors remain outside this conservative construction relaxation and are fully
included in the independent final contact audit; omission gives no clearance.

`disjunction.py` explores these declared alternative halfspaces with one shared
4096-active-intersection / 64-node allocation. All exact bend roots come from the
existing endpoint/guide rotation factorization, not saved route angles or fold
sign permutations. Within an arrangement, the linear objective is total straight
length; no guide-error priority, witness-created constraint, post-hoc bend repair,
added event or physical length cap enters this constructor. Finite search order
can still produce poor overall length and incomplete branch coverage.

One run on E004/057 N3 used endpoint/profile/radius inputs only. Four algebraic
roots were derived; root (0,0) consumed 4096 intersections over57nodes and returned
one supplied-constraint allocation before exhaustion. The other three roots were
unattempted. No root was completely explored. The initial construction receipt's
`roots_completed: 1` counts a returned allocator call, NOT a completed root search;
its `work_limit` disposition is authoritative. Preserve that receipt and this
explicit clarification. No automatic retry or enlarged budget followed.

The retained route is295.6961095mm for a14.4151078mm endpoint chord. A separate
full occupied-material self-contact check reports separated (523pairs), and both
finite connector proxies are clear (28cells), including adjacent material checks.
Cap position error1.38e-13mm; frame-vector error5.27e-16. This is a useful clearance
result with an excessive detour, not a reasonable-shortest route, proof of correct
F4 sign selection, complete physical qualification, native BRep or fresh validation.
Whole-piece conservative envelopes and depth-first branch ordering are remaining
limitations. Root-first work exhaustion prevents a length comparison across roots.

Measured CPU: preparation.126388s, allocation.175007s, independent audit.113431s;
sum.414826s, excluding cold import/startup and graphics. The measured construction
subtotal is.301395s; including the audit exceeds.4s by.014826s and is retained for
inspection under the user's test policy. Do not label this an overall timing pass.

The Fusion scene is one amber sampled material mesh with A/B and E-NEW-F1..4
labels, grey proxies and an explicit excessive-detour warning. Ownership
ribbonDiagnostic/owner=resume3388 replaces the verified3385/3386five-stage scene;
no persistent BRep/sketches or hidden old geometry. Receipts and final viewport
are under artifacts/verification/resume3388/.18focused tests pass; changed code
Ruff/format and IDE checks clear. Old gym/selected solver behavior is unchanged.

## Checkpoint 3389: length-bound frontier comparison — unsuccessful

One separately authorized diagnostic retained the same E input, support constraints,
4096-intersection/64-node limits and2wall-second construction allocation. New
`frontier.py` compares all root endpoint relaxations first and maintains a shared
best-first frontier of separation arrangements. Priorities include fixed fold
material plus diameter-scaled optimized straight length. Children inherit only
completed parent bounds; incomplete LP costs cannot establish a pruning bound.
The old depth-first implementation is preserved for historical provenance and is
not modified or selected by this change.

All four endpoint-only roots were measured. Root0produced a37.537907mm relaxation;
roots1..3returned `no_checked_vertex` under the unchanged fixed-angle affine model.
That is not a physical infeasibility proof. Search then reached64LPnodes/2320active
intersections with no allocation satisfying all supplied constraints. Root0used61
nodes; the other roots used one each. No work/time limit was expanded and no replay
followed. The visible37.54mm route is the rejected endpoint-only inspection point,
NOT a feasible or improved solution from this traversal.

Independent checks confirm actual self-penetration (201pairs, pieces1/3) and End B
proxy intrusion (16cells, piece4). Both endpoint poses close: position error3.0e-14mm,
frame-vector error5.07e-16. Numerical timing: preparation.122745CPU, allocation
.097246CPU, audit.077501CPU, named-stage sum.297492CPU seconds, excluding startup and
graphics. LocalRSS32672KiB/minimum56%free; displayRSS439392KiB/minimum38%free.
No native construction, endings, fresh validation or full physical qualification.

This trial does not improve geometry reliability or establish that ordering fixes
F4. It shows the fixed-angle alternative roots did not furnish usable closed
allocations here, while exploring the sole checked root more broadly did not reach
a feasible arrangement in the finite pool. Do not continue traversal-only tuning
or silently enlarge its budget. The remaining construction question is coupling
bend/guide orientation choices with position and clearance from the outset; that
requires a separately frozen design/test, not another post-hoc sign correction.

Fusioncurrentowner=resume3389, numbered1rejectedmesh/A/B/E-BF-F1..4labels. Red
identifies involved material pieces, not penetration extent; crosses/leaders locate
exact witnessed intersections. Prior3388owner is hidden numbered2as the sole
immediate comparison; both are in the same scratch with0persistentBRep/sketches.
22focused tests pass, changed code Ruff/format and6IDEchecks clear. Executed runner
and packet snapshots retained before import/format-only cleanup. Final receipts
under artifacts/verification/resume3389/. No selected gym/production changes.

## Checkpoint 3390: displacement-directed exact factorization — closure declined

The user clarified that backwards means the broad spatial turn, not merely the
sign of a local fold angle. A retained-direction readback shows F1/F2 progressively
improving projection on the A-to-B chord and F3/F4 worsening it; both prescribed
terminal tangents themselves have negative chord projection. Therefore requiring
every bend to increase that projection would conflict with the input. No such
new physical acceptance rule was added.

Source inspection found a concrete missing construction input: the balanced-bank
rotation factorization matches frame rotation without using stage displacement.
`directed_orientation.py` instead derives an exact position-directed factorization.
For relative quaternion q=(w,x,y,z), first factor p=(a,b,c,0), its intermediate
forward tangent is h=(1-2c²,2bc,-2ac). The second factor's crease-plane condition
is a*z-b*y+c*x=0, equivalently (x,y,z).h=x. Feasible unit h lie on a circle with
center x*v/|v|² and radius sqrt(1-x²/|v|²), where v=(x,y,z). Projecting the desired
stage displacement into this circle's plane gives the maximizing heading directly.
Reconstruct p=(-h.z/(2c),h.y/(2c),c,0), then p^-1*q. No sign trials, added events,
angle grid, target adjustment or post-hoc reversal is used. Degenerate exact
constructions remain explicit; unsupported longitudinal creases raise.

Nine analytical tests pass: known asymmetric fold pairs recover their feasible
requested intermediate heading; alignment dominates both legacy balanced roots;
proper rigid transformations preserve local factors; pure longitudinal degeneracy
retains the exact existing three-fold construction. Initial five test failures
were Vector3-versus-pytest.approx comparisons, not geometric mismatches (components
agreed around1e-15); replaced with vector-distance checks at the same1e-10arithmetic
tolerance. This numerical rotation-contract tolerance is not physical acceptance.

One frozen E diagnostic then changed only this initial orientation construction.
The intermediate stage alignment dots improved from[-.509365,-.383400] in the
previous selected balanced branch to[.999939925,.999939925]. However, the resulting
single fixed-angle chain had no checked nonnegative endpoint closure. Only10active
intersections/oneLP were needed; no clearance search, route output, physical audit,
native construction or display change followed. Preparation.033803CPU/.033807wall;
allocation.000472CPU/.000472wall. LocalRSS27648KiB/minimum54%systemfree.

A separate read-only algebraic explanation reconstructed those exact factors
without an allocation retry. An exact rational dot-product certificate on the
stored floating affine columns finds an axis for which every nonnegative straight
ray projects nonnegatively while the required displacement projects negatively,
even including the original1e-8component residual allowance. This excludes THIS
fixed-angle allocation independent of length/CPU; it does not prove the physical
layout infeasible. Full receipt and rational coefficients:3390/explanation.json.

Outcome: FAILED construction, not a corrected ribbon. Direction alignment and
orientation matching alone do not guarantee positional closure. Do not pursue
another sequential heading-first/length-second tuning loop. The derived heading
circle supplies the missing continuous construction freedom, but its choices must
be solved jointly with nonnegative lengths and clearance before a new trial.
No claim that all four backwards bends, shortest-path behavior or generalization
are resolved. Existing3389rejected scene and3388immediate comparison are unchanged.
All31related focused tests, changed-file Ruff/format and IDE checks are recorded
under artifacts/verification/resume3390/. Selected gym and production remain unchanged.

## Checkpoint 3393: existing added-stage mechanism — complete route, rejected

The user requested exercising new bend events with new angular and crease freedom,
not simply reordering existing bends, and keeping complete A-to-B routes as the
diagnostic output. The proposed natural placement-and-trimming construction is
recorded as an alternative, not selected or implemented. Passing through B would
still require its full ordered frame; trimming alone cannot correct orientation.

This checkpoint changes no maintained solver implementation. One bounded retained
E diagnostic exercises the existing `Frames.inserted_parameters` and `chains`
entry points with the unchanged affine clearance frontier. The cumulative-turn
rule adds a guide site at0.095654452 beside0.5, deriving eight exact algebraic roots
with six folds each. Angles/banks are newly derived, not permuted old bends. Within
each root they remain fixed during allocation; this is NOT the missing continuous
joint angular/clearance solver and does not establish that six bends suffice.

All eight endpoint relaxations were attempted. The shared4096active-intersection
pool exhausted at39LPnodes, with zero allocations satisfying all supplied
exclusions. The retained26.554763747mm endpoint-only relaxation closes both frames
(position8.79e-15mm, vector3.61e-16), but independent full-material checks witness
self-penetration on actual pieces3/5(191pairs) and START connector intrusion on
piece1(8cells). The hardware audit stops at that witness; it does not establish
End B clearance or an exhaustive violation inventory. The first four fold angles
change while the final pair's angles remain the prior midpoint-to-B factorization.
Extra guide stages alone therefore do not resolve spatial placement/clearance.
No automatic station/sign retry, larger budget, native build or fresh credit.

CPU preparation.538129s, allocation.304494s, independent audit.091607s; named-stage
sum.934230s, exceeding.4s by.534230s, excluding startup/graphics. The CPU-warning
policy allowed output; this is not a timing pass. Local minimum56%free/RSS54912KiB;
display minimum58%free/RSS647488KiB. Four artifact helpers pass Ruff/format and IDE
inspection. No application tests repeated for reuse of unchanged solver machinery.

Fusion now owns visible resume3393 six-bend rejected mesh(10320triangles), labels
E-6-F1..6/A/B and exact failure markers. Red denotes involved material, not full
penetration extent. The sole hidden immediate comparison is resume3389four-bend
rejected route. Exactly owned obsolete resume3388was retired after preserving its
receipts; no BRep/sketches exist in either retained component. Separate callback
verified both owners and idle document8aea1905-1e8b-4f6f-bd5f-6107d1a26d7e.
Receipts/viewport: artifacts/verification/resume3393/. No production promotion.

Checkpoint3392 inspected the retained3389complete route through the shared Ledger
and four distinct instant-camera Fusion exports, without a probe/solve/audit.
Initial animated exports repeated one frame; instant exports are authoritative.
Checkpoint3391unclosed preparation was cancelled before any live Fusion mutation.

## Checkpoint 3394: two outward terminal approaches — clear, excessively long

The user authorized testing outward unwrapping before replacing route discovery.
New unselected `terminal_approaches.py` derives a common bridge direction between
the existing endpoint guide's outward handles A+tA*chord/3 and B-tB*chord/3. Its
ordered width bisects independently transported endpoint widths; degeneracy stays
explicit. Existing exact rotation roots factor A-to-bridge and bridge-to-B. New
whole-fold support rows keep each terminal turnaround on its own open mating
halfspace, using +tA and -tB while preserving A-to-B material order. Both terminal
frames and corridor/clearance rows are solved simultaneously in the existing
affine allocation. B is constrained by fixed endpoint equations, not post-build
reanchoring. No random heading, angle/sign retry, radius growth or target motion.

These outward corridors are a restrictive construction choice, not an additional
physical rule. The chord/3 guide-handle and width-bisector conventions do not
discover arbitrary routing corridors. Angular factors remain fixed during length
allocation; a continuous coupled angle/length/clearance solver is not implemented.
Six analytical tests pass: exact ordered terminal rotations at three scales,
proper rigid covariance, full-width/thickness sampled support containment with
the correct B outward sign, and explicit ambiguity/resource failures. Tests do
not establish physical compliance or fresh-layout generalization. Focused Ruff,
format and six changed-code IDE inspections are clear. No full QA run.

ONE historical E diagnostic, four roots/fourfolds each. All four endpoint/corridor
relaxations were attempted; only root0returned a checked allocation. Its initial
49.615928mm corridor relaxation is NOT clearance-certified or displayed. The
shared4096intersection pool exhausted at56LPnodes after retaining a376.213037mm
allocation satisfying all supplied corridor/exclusion rows. No global or even
completed supplied-model minimum is claimed; other fixed-angle roots returning
no_checked_vertex do not establish layout infeasibility. No limit enlargement.

Independent full occupied-material audit on that retained376.213mm route reports
self-contact separated497pairs, both finite connector proxies clear24cells,
cap position4.78e-13mm and frame-vector4.92e-16. This opens the knot under the named
checks but uses an excessive detour for a14.415108mm chord: it is NOT a reasonable
short usable solution, native result, full physical qualification or fresh pass.
Preparation.114767CPU + allocation.186902CPU + audit.106187CPU = .407856seconds,
.007856over .4target, excluding startup/graphics. CPU warning preserved output.
Minimum systemfree55%/localRSS33264KiB; displayfree56%/RSS468512KiB.

Fusion visibleownerresume3394 is the complete outward route, labelsE-O-F1..4,
explicit excessive-detour/no-fullqualification warnings and0BRep/0sketches.
Sole hidden comparisonresume3393 is the preceding sixfold rejected knot.
Exactly owned obsolete3389was retired after receipts; no unrelated geometry
changed. Separate callback verifies same idle document and2owned graphics groups;
viewport.png reviewed. Receipts: artifacts/verification/resume3394/.
No native/endings/probe/newvalidation/production promotion. Next unresolved issue
is compact spatial discovery with changing angular placement, not more straight
growth or another guide-stage insertion under the same fixed-angle construction.

## Checkpoint 3395: soft waypoints and movable hinges — no accepted step

The user authorized trying waypoint-guided kinematics. New `waypoints.py` supplies
soft position balls at the original outward guide handles, with radius equal to
profile half width and ordered material landmarks after the departure hinge group
and before the arrival group. Intermediate orientations are free. `Hinges` reuses
the finite-radius material model's angle/bank/straight coordinates, fixed radii
and material order, but uses full ordered-frame rotation residuals and does not
lock fold signs. Removed-fold landmark ambiguity is explicit. A free ball-joint
swivel or arbitrary ribbon strain is not introduced.

New `waypoint_solve.py` tests local mobility of an ALREADY COMPLETE route. It does
not plan an initial route, insert required hinge events from arbitrary waypoints,
or search different hinge counts/corridors. Starting here from3394is a selected
diagnostic, not fresh route discovery or generalization. Its objective is squared
radial excess outside the two waypoint balls plus squared complete material
length, normalized by immutable initial length. Finite joint sensitivities drive
a projected gradient with six cap constraints; existing bounded Newton retraction
restores actual ordered caps before certification. Every accepted proposal needs
full occupied-material self-contact and both connector certificates. Clearance
currently VETOES proposals; it does not yet steer the projected joint direction.
Certificates concern individual configurations, not swept motion between them.

Six analytical tests pass: free fold/crease coordinates with fixed geometry
identity, nonzero half-turn residual, zero preference inside a waypoint ball and
explicit landmark loss, objective derivative consistency, and actual closed-cap
motion with both accepting and rejecting certificate stubs. Stub tests verify
control flow, not physical clearance. Ruff/format and all seven changed-code IDE
inspections clear. No broad/application QA or production integration.

ONE E diagnostic spent1action/4Newton/2closedproposals,0accepted. Full proposal
313.957822mm versus376.213037mm baseline, score.397825436 versus.563236379;
half proposal345.032962mm/score.476703262. Both exact closed proposals had actual
straight0/straight4penetration, using376+330=706sharedpairs. Hardware was unattempted
inside the run after those self-contact failures. Original complete clear baseline
is the solver result; it receives no new pass/progress credit. Geometry/certification
.100562CPU/.100659wall, minimum57%free/RSS26480KiB; no CPU/work/resource exhaustion.
The ordinary two halvings failed; no retry or allowance expansion followed.

The FIRST chronological closed proposal was separately frozen for inspection,
not substituted for the result. Its one independent audit confirms the same
0/4penetration376pairs AND EndB intrusion onpiece6in54cells; caps2.65e-12mm and
frame7.89e-16. Audit.100536CPU/.100546wall, min53%free/RSS26160KiB. Named-stage sum
.201098CPU excludes startup/source-freeze/render. No native/endings/fullqualification.

Fusion visibleownerresume3395shows only this rejected313.958mm complete proposal,
E-K-F1..4/A/B, red involved material/witnesses, green soft-waypoint regions and
preference lines explicitly NOT material. Original clear3394is the sole hidden
comparison; obsolete owned3393retired after receipts. Two0BRep/0sketch components,
same idle document. Displaymin49%free/RSS308816KiB. Initial black labels had poor
contrast with current dark background; a separate presentation-only callback
changed text/leader colors, leaving material unchanged. Authoritative screenshot
viewport-contrast.png; contrast-result.json preserves this display-only provenance.
Receipts under artifacts/verification/resume3395/. Selected361/production unchanged.

This proves bounded coordinated kinematic motion is available, not that it yields
a usable route. The immediate missing mechanism is clearance constraints in the
joint-motion equations. More attraction/shortening steps would repeat collision,
and arbitrary waypoint/hinge discovery remains a separate unimplemented capability.

## Checkpoint 3396: clearance inside hinge motion — restoration declined

User authorized one clearance-guided diagnostic on the same complete3394baseline.
`waypoint_motion.py` extracts the prior cap-only strategy without changing its
admission/work rules. `clearance_planes.py` derives full-width/thickness moving
projection bounds from current material and finite connector proxies, using
intrinsic axes/cross products and stable ordered material regions. For each
nonneighbor material pair or material/box relation it retains the largest existing
signed separation; the thirteen closest supported relations fit the existing
sixteen-update inequality projector. Own mating straights use connector-outward
planes. Unsupported and capacity-omitted relations remain explicit audit duties.
No saved collision coordinates, specimen-specific pair list or angle trials.

`clearance_motion.py` projects the unchanged waypoint/length gradient with six
terminal-frame equations, selected clearance rows and coordinate bounds jointly.
The reference translation is algebraic only; no material is placed at a potentially
out-of-domain reference. The SAME selected planes remain in bounded nonlinear
restoration. Actual ordered caps and nonlinear plane bounds precede independent
contact/hardware certification. Scalar support extrema can be nonsmooth; linear
feasibility is never a physical certificate. The tighter existing mating guard
supports contact arithmetic; the1e-8mm support guard is internal bound consistency,
not a change to inclusive0.01mm dimensional acceptance.

ONE source-pinned E diagnostic: all46guidance relations supported, thirteen selected
and33capacity-omitted. Selected rows include the prior failing material0/4relation
and both own-terminal mating relations. One joint descent direction was obtained,
but BOTH permitted proposal scales failed bounded nonlinear restoration:
1action/6corrections/2proposals/0accepted, no_accepted_step. No closed proposal
reached the independent audits:0contactpairs/0hardwarecells. The unchanged clear
376.213037mm baseline remains the result; no new pass or improvement credit.
Geometry-stage.132376CPU/.132389wall, within.4CPUtarget/2wall; minimum56%systemfree,
maximumsampledRSS26960KiB. No resource stop, retry, budget expansion, native build,
new display, fresh configuration or full physical qualification.

This narrows the immediate failure to joint nonlinear restoration; it does NOT
prove physical infeasibility, insufficient hinge count, or a particular numerical
cause. Current receipts retain the selected planes and proposal dispositions but
not intermediate correction vectors/residuals, so they cannot distinguish a
nonsmooth derivative, working-set decline, conservative-plane restriction or
per-proposal correction exhaustion. Preserve this failed attempt. Before another
geometry experiment, improve stage-level evidence rather than changing limits or
adding route events without that distinction. The viewport is still3395's rejected
313.958mm proposal, not new3396geometry;3394remains its hidden comparison.

Nine focused analytical tests pass (six existing kinematics, three new projection,
relation-accounting and nonlinear-admission checks). Initial new test incorrectly
required unsupported relations on a separated analytic fixture; corrected to count
ALL relations, without changing solver behavior. Ruff check/format and six changed
code/runner IDE inspections clear. Historical3395solver source archived before
strategy extraction; old receipts unchanged. Production/selected361/852unchanged.
Receipts: artifacts/verification/resume3396/. Goal2979 remains unachieved.
# Intermediate-frame reachability diagnostic3407

`frame_reachability.py` tests one necessary condition before physical acceptance:
whether the fixed endpoints can be connected with nonnegative straight lengths
on a retained algebraic bend branch. It reuses `reduced_joints.kinematics.Joint`
and `moved`; it does not add guessed rotation roots or independent fold-sign fixes.
For each frame, a three-dimensional nonnegative least-squares projection enumerates
at most26 supports for five straight slots, with original-coordinate KKT checks.
The unique projection residual supplies the gradient of half squared closure gap;
six centered1e-5radian probes differentiate the exact re-factorization at fixed
optimal lengths. At most four residual-directed frame updates/two halvings each
are allowed, capped at0.2radians per update. Branch/count changes decline explicitly.
The first ordered-cap-closed route stops this phase for independent auditing.
This does not optimize clearance or full material length and is not a completed
generalized routing solution. Internal rank/KKT/difference gates are arithmetic
dependencies; the existing tighter mating-frame check is required by contact proofs.

ONE retained E step018 branch1,0 diagnostic completed under the frozen scope in
`artifacts/verification/resume3407/`: two updates/two proposals/78 active supports,
no halvings or work/time exhaustion. Shared-frame change0.516299degrees removed
an initial closest positional gap0.200173mm. The32.817766mm complete route closes
caps at1.3144e-14mm; sampled material metric error4.44e-16. Geometry.024781CPU/
.024786wall; separate contact.074148CPU/.074152wall. These timings include the
recording done inside each phase but exclude startup/archive/export and the final
sampled material check. Combined named phases.098929CPU, below.4target. Minimum
actual free61%, maximum sampled localRSS26800KiB; source pins matched.

Self-contact FAILED:425 pairs found an occupied-material inverse-map witness
between piece2/5, ordered straight slots S2/S4 (bridge after F2 and final arrival
straight). Hardware audit unattempted after contact rejection. No native BRep,
fresh-input or full-qualification credit;0accepted/1examined retained layout.
Original raw observations and failure remain immutable. Display-only capture
copies observed chronology and adds the measured witness as stage010; same owned
Fusion viewer/component reused, preceding current scene archived, existing hidden
comparison retained. No solver module loaded into Fusion. The underlying phase
establishes that the frame variable can remove this reachability obstruction;
it has not established a collision-free outlier repair. No second trial scheduled.

Eleven focused analytical tests passed, including cone projection with dependent
columns, exact geometric sensitivity, stop propagation and no physical acceptance
from closure. New module/test and the two artifact runners passed Ruff/format/IDE
checks. Native frozen failure capture was inspected; all four canvases paint.

## Distinct positional guide3410

User directed a separate guide waypoint rather than moving the intermediate
orientation reference. `guide_waypoint.py` introduces `GuideWaypoint(position)`
with no orientation. `normal_guide` authors a separate point using the minimum
local-normal translation placing both endpoint centers at least half the occupied
ribbon width on one side of its plane. This is not connector-envelope clearance.
The original immutable intermediate frame remains unchanged.

`fit` enforces that position along the central straight between the two retained
bend groups. Incoming/outgoing travel is nonnegative and projected independently
with the existing checked cone implementation, at most26 supports per half.
Central travel is recombined into one continuous chain; no pose reset at an
unreached waypoint, new folds, branch switches, radius growth or orientation
adjustments. A0.01mm waypoint gate plus existing analytic-proof mating-frame
preconditions only permits separate audits; it does not establish physical success.

ONE retained E branch1,0 diagnostic used frozen final3407 orientation and the
3.225650mm offset guide, with1.2mm endpoint-center margin. Two projections,
16supports,0.003157CPU/0.003159wall seconds including pre-display journal work.
Incoming waypoint error3.339768mm, onward projection gap0.975615mm; continuous
recomposed chain cap error3.194092mm. Positional rejection; contact/hardware audits
unattempted,0nativeBRep/0fresh/0fullyqualified,0accepted/1retained diagnostic.
No retry. This fixed bend chain cannot reach this point; no global infeasibility
claim. Minimum actual free56%, localRSS25264KiB; source pins unchanged.

Four new analytical tests passed after correcting a mating-helper call signature;
six unchanged reachability tests also passed. Ruff/format and three IDE paths clear.
Frozen five-stage viewer distinguishes orientation/guide at003 and measured miss
at004. Same owned scene/persistent host reused; all four canvases painted, capture
inspected, restoredstep001. Artifacts: `artifacts/verification/resume3410/`.

## Waypoint-first bend construction3411

User authorized deriving bends after positional subdivision. New unselected
`waypoint_construction.py` constructs A-to-guide and guide-to-B boundaries before
factoring rotations. The guide position and original intermediate tangent/width
remain fixed. Each stage derives a chord heading and bisects transported endpoint
widths, then considers its exact algebraic rotation branches. These two internal
stage frames are construction choices, not extra positional waypoints. No angle
grid, saved-route initialization, radius growth or frame-refinement loop runs.
At most8 branches/8 folds/10 projections/260 active supports are permitted.
The shortest observed closed projection is selected per stage; if none closes,
minimum residual is retained as diagnostic. This is not global length optimality.
The existing distinct-waypoint fit recomposes one continuous complete chain.

ONE retained E diagnostic: same3410 waypoint and final3407 intermediate frame,
8branches/8folds/260supports, selected roots(1,1)/(0,1). Both stages and complete
caps close; waypoint error1.2561e-15mm, caperror8.3791e-15mm, length24.569960mm.
Geometry.072477CPU/.072812wall including observed branch capture; independent
self-contact/hardware.052695CPU/.053129wall, combined named CPU.125172<.4target.
Startup/source freeze/archive/export/native graphics and full material/native
qualification excluded. Minimum actual free55%, localRSS27264KiB, pins matched.
Self-contact SEPARATED380pairs. Hardware FAILED after9cells: original occupied
point in End A clearance proxy, piece4 = ordered straight S3 afterF3. The checker
stopped at that witness; remaining hardware checks unattempted. This is a declared
connector proxy, not measured hardware.0accepted/1retained diagnostic;0nativeBRep,
0fresh inputs,0fullyqualified. No correction/retry followed the first rejection.

Three new analytical tests plus four guide tests passed; after structured-root
cleanup the three new tests passed again. Ruff/format and five changed Python
paths clear in IDE. Frozen journal contains15observed stages. Derived16-stage
display corrects the final raw unresolved label to rejected from the saved
hardware witness and adds proxy wireframes/strict point marker. Original raw
evidence unchanged. A separate label-only revision preserves all geometry and
statuses after observed text overlap; native capture inspected, all4canvases
painted/nohosterror, same scene and persistent host, restoredstep001. Numerical
modules not loaded into Fusion. Receipts: `artifacts/verification/resume3411/`.

## User-directed opposite-side guide3412

User explicitly requested moving the guide to the other side after3411's hardware
rejection. Same solver, A/B poses, profile/radius and final3407 intermediate frame.
Only guide position changed: negative-normal offset-3.225650mm, signed A/B plane
distances+5.251300/+1.2mm. Minimum opposite-side translation retains the same1.2mm
endpoint-center margin. No automatic alternate-side policy was added.

ONE retained E attempt:8branches/8folds/260supports, roots(0,0)/(1,0),36.893736mm.
Waypoint error1.1173e-14mm/caperror8.9702e-15mm; both stages close. Geometry
.064643CPU/.064690wall; self-contact.063247CPU/.063301wall, named CPU.127890<.4.
Self-contact FAILED478pairs: piece1/3 = F1/S2, strict occupied-material interiors
share the original witness point. Hardware unattempted after self-penetration;
this does not establish whether the original A-proxy intrusion was removed.
0accepted/1retained diagnostic,0nativeBRep/0fresh/0fullqualification; no retry.
Minimum actual free48%, localRSS27552KiB; pins matched. Original3411 remains failed.

Raw15-stage evidence preserved; derived16-stage frozen display marks F1/S2 at016
and corrects the final raw unresolved label from the recorded penetration result.
Same owned scene/persistent host reused,4paintedviews/noerrors; native capture
inspected, restored001. Solver code unchanged; no unit tests repeated. Runner/
display Ruff/format/IDE clear, source and complete changed-helper diff reviewed.
Receipts: `artifacts/verification/resume3412/`.

## Clearance before commitment3413

User directed shaking out the planning-order weakness. New unselected
`clearance_commitment.py` shares the original stage inventory and complete-chain
fit through extracted `stage_choices`/`combine`; the original `construct` retains
its closure/length-only policy. The new policy checks exact allocated closed
stages against themselves and both original connector proxies before eligibility,
then checks any complete combination before commitment. Memoization applies only
to that immutable allocated stage, never its entire algebraic root or layout.
Hardware context uses original A/B targets without changing placed geometry;
only actual mating frames obtain exemptions. No fictitious guide connector exists.
Known or unresolved failure prevents commitment; it is not a corrective motion.

Frozen scope: same retained E, negative3412 guide, final3407 orientation and fixed
targets/profile/radius. At most8branches/16pairs/4complete combinations/468supports,
shared planning2048contactpairs/512hardwarecells,2wallseconds/.4CPUwarning target;
independent final audits only for a planning candidate. No continuous clearance-
guided motion, event freedom, side correction, radius growth or production change.

ONE attempt:8branches, four closed stage proposals (two per half). Both closed
A-to-guide proposals self-penetrate: roots(0,0), F1/S2,291pairs; roots(0,1), S1/S4,
135pairs. Thus all four closed-stage combinations are ineligible without checking
B; zero complete-combination actions/committed candidates/hardware cells/final
audits. Shared planning426pairs,260supports including inspection-only composition.
Measured .138897CPU/.138898wall seconds including journal capture, below.4target;
source pins matched, actualfree>=56%, localRSS<=27904KiB. No numerical retry.
0accepted/1retained diagnostic,0fresh/nativeBRep/fullyqualified ribbons.
The failed A allocation is detected before combination; this neither solves E
nor proves that alternative allocations, guide motion or event mobility cannot.

Inspection-only fallback is87.083125mm, roots(0,1)/(1,1), not the original shortest
closed3412 pair: its diagnostic fallback key ranks tiny projection residuals even
for closed stages. No acceptance or compactness credit; no correction run followed.
Raw16steps retained; derived display adds two original strict contact witnesses at
steps012/013. Same owned scene/persistent host,4paintedcanvases/noerrors; screenshot
inspected and restored001. An initial mkdir preparation stop met a precreated empty
directory before Fusion mutation; reviewed/recorded and reused it, no solve replay.
Artifacts: `artifacts/verification/resume3413/`.

Six new policy tests plus three construction/four guide tests pass. Decision tests
explicitly stub closure/contact boundaries, granting no physical geometry credit.
They cover failed/unresolved stage rejection, complete cross-stage checking,
global hardware attachment context, shared work pools and cancellation/replay.

## Overlap-inclusive planning3414/3415

User authorized coupling bend placement and clearance. `clearance_planes.select`
now has explicit `Guidance.PRESERVE` (historical default, zero to six hinges) and
`RESTORE` (up to eight). Restoration includes negative conservative support gaps
instead of excluding them. Thirteen worst relations receive half-current-deficit
targets; already separated relations target zero. These negative intermediate
targets are numerical continuation, never acceptable output clearance. Immediate
neighbors/capacity omissions remain final audit responsibilities. Whole-piece
bounds can overlap without real contact; their magnitudes are not penetration depth.

New unselected `OverlapMotion` shares actual geometry/constraints and nonlinear
restoration with `ClearanceMotion`. Its least-norm direction uses all six ordered
cap rows and selected inequalities together, without a competing length objective.
`planning_restoration.run` separates infeasible numerical state from certified
output. Four actions,24shared Newton corrections,eight proposal scales,nine support
scans,16working-set updates/projection;2s wall/.4CPU warning target. It refreshes
all support relations before advancing any closed numerical state. Candidate
commitment additionally requires the existing full contact/global hardware Gate.
This is local restoration of one complete derived chain, not cold route discovery.
Angles, banks and straight lengths are free; radius, eight-event order, profile and
A/B targets fixed. Experimental waypoint is NOT hard-constrained during this test.

3414 ONE retained E attempt: original shortest closed3412 chain36.893736mm;
92relations/13selected,0unsupported/79capacity-omitted. First projection declined,
no proposals/corrections/audits; .176174CPU/.176199wall. New continuation had asked
fixed mating caps to improve1e-10mm support rounding, unlike preservation policy.
3415 reviewed correction preserves the same existing1e-8mm support-consistency
guard before applying half-gap targets. Analytical regression added; no physical
acceptance tolerance changed. Original3414 sources/results archived unchanged.

3415 same retained E under newly frozen scope: projection completed, one action,
two uncommitted proposals, nine corrections, zero closed progress/candidates.
First nonlinear correction declined at its third correction; second exhausted six.
No contact/hardware/final audits: neither proposal qualified for them. .934326CPU/
.935885wall; CPU target missed by.534326s, finite2wall held. Actualfree>=51%, local
RSS<=29840KiB, pins matched at execution. No further numerical retry followed.
Across3414/3415: ONE retained independent configuration, two diagnostic attempts,
0accepted/0nativeBRep/0fresh/0fullyqualified; named-stageCPU1.110500s total.

Saved matrix/delta algebra (no route replay) shows first step.759101 of projected
delta: predicted cap gap1.31e-14mm versus actual1.176606mm, rotation mismatch
.027035rad. This identifies poor prediction at the attempted finite step, not a
proof of an incorrect derivative. Last second-proposal state cap gap.419757mm;
F1/S2 support overlap worsened.418263->.766528mm while another bound improved.
Neither loosening dimensional accuracy nor accepting these states is justified.
Next investigation should validate cap-preserving motion/prediction before more
route refinement. Exact rows, residuals, axes, coordinates and correction states
are retained to avoid another blind geometry iteration.

Code review caught an unintended zero-hinge domain exclusion; restored historical
domain and added regression. This post-run guard-only change does not affect the
eight-hinge run branch; exact executed source archived3415/executed-sources, with
original source-check retained. No geometry replay to re-label its result.
Seven new tests plus three clearance/11history tests pass; six unchanged waypoint
tests passed earlier. Ruff/format and all seven changed Python paths clear in IDE.
No broad QA or native construction. Frozen41step display shows both raw proposals
at007/017 and all correction states, metadata steps hold explicit previous observed
geometry; final040 rejected-state/041 retained-original comparison. Same owned
Fusion scene/persistent host,4paintedviews/noerrors, screenshot inspected/restored001.
Artifacts: `artifacts/verification/resume3414/` and `resume3415/`.

### Bend sequence analytical control (2026-11-21)

Stopped refining preplanned invalid chains after 3415. The new question is
whether occupied material can constrain the sequence before later events depend
on it. The first control holds a half turn, bridge, and quarter turn fixed, then
extends the exit toward an earlier straight. Independent planar geometry puts
first contact at 3.50 mm; the centerlines meet only at 4.00 mm.

With the existing default contact walk, 3.49 mm was separated in 16 comparisons
(0.001691 CPU s); 3.51 mm remained unresolved at subdivision depth after 430
comparisons (0.024844 CPU s). That result is retained as unresolved. With one
existing affine witness proposal allowed per walk, the same runs were separated
in 16 comparisons (0.001533 CPU s) and proven penetrating in 9 (0.000882 CPU s).
Both strict material inverses verified the interior witness at approximately
(6, 0, 0.494) mm, in the entry and exit runs. Shared bounds per mode: 2048
comparisons and 2 wall seconds. No source solver or physical rule changed.

Regression: `tests/test_ribbon_bend_sequence_contact.py`. These are analytical
material controls: zero independent gym layouts, native attempts or post-build
audits. The limit is known from this geometry; the contact check does not yet
derive a bound for an unknown route. Next isolate that translation from a contact
fact to a constraint on the straight length, then compare sequence discovery on
fresh complete layouts with and without early constraints.

### Fixed connector early pruning control

One analytical boundary-value fixture, two known sequences, and the same
full-contact audit in both modes. A and B remain fixed at (0, 0, 0) and
(6, 0, -5) mm, with travel directions +X and -Z. The returning sequence
needs a 9 mm straight exit to close. A strict material witness at (6, 0, 0)
shows that every exit continuing beyond 4 mm on that pose contains overlap.
This is a sufficient exclusion bound, not the earliest contact location.
The direct quarter turn uses a 1 mm exit and closes with separated material.

Without the early bound: two assembled branches, 12 final-audit comparisons,
0.001067 CPU s. With it: one assembled branch, two early pair checks plus three
final-audit comparisons, 0.000507 CPU s. Both modes returned exactly the same
separated route with matching ordered caps. Each mode had 2048 shared
comparisons and two wall seconds; sampled system free was 50% before work and
peak test command RSS was about 42 MiB. Two focused tests, Ruff and IDE checks
passed. Timing is one observation, not a solver performance estimate.

`exit_limit.py` only derives negative bounds against earlier straight runs;
a missing witness makes no clearance claim. No production or active gym path
uses this screen. Zero fresh gym cases, native attempts or post-build audits.
Next test whether a discovery method can use these bounds on unseen layouts
without preselecting the alternate sequence.

### Endpoint-only gym pilot

`sequence_discovery.py` derives direct and two-stage algebraic rotations from
fixed caps, solves nonnegative straight lengths without a fixed waypoint,
and tries ranked placements under shared caps/contact/hardware limits. The
paired variant runs early negative straight checks before appending a run.
The bound applies to that exact placement, not the entire rotation family.
This is one allocation per family, not continuous bend-pose discovery.

Three fresh separated-cubicle gym cases planned and numerically evaluated:
N1 inward, N3 with 31-degree roll, and N4 outward with 47-degree roll. Both
arms passed ordered trunk caps, self-contact and terminal proxy checks on
3/3, with identical routes. Every selected route passed its first full audit.
The early arm used three extra straight-pair checks per case, zero prunes;
no fresh planning benefit was demonstrated. Solver-arm CPU 0.010767–0.024338 s,
including source checks, within 0.4 s. Per arm: six roots, at most 128 vertices
per root, four placements, 2048 shared pairs (32 early maximum), 512 hardware
cells and two wall seconds. No retries. Minimum sampled system free 55%;
local RSS at most 25104 KiB.

The frozen N3 route built as one transient Fusion trunk in 0.842 s, with 152
faces and 156.344 mm³ positive volume. One trunk attempted/built; end branches,
native fidelity and complete post-build compliance unattempted. System free
52% at launch; sampled Fusion RSS at most 559568 KiB. Original scratch
graphics preserved. No production or active gym solver change. Focused
regressions: three passed. Receipts: `artifacts/verification/sequence-gym-pilot/`.

### Tight paired gym pilot

Five fresh separated-cubicle cases frozen with 300% void and 160% zone depth.
Two evaluated, two modes per case, zero native attempts or post-build audits.
Three unattempted after the first jointly unresolved case, with no retries.
Both modes found the identical 14.094253 mm N2 trunk on case 01. In case 02
(N4, outward-facing, 58° roll), both modes rejected the shortest allocation
for connector hardware intrusion. The other closing allocation had a
51.006935 mm straight slot, with a strict overlap witness 3.595570 mm along
the run. Early screening pruned it before assembling the rest; the late arm
assembled it and rejected it on full self-contact. No feasible alternative
was found in either mode. This proves transfer of early rejection on one gym
layout and does not establish a higher solve rate.

Case 02: late 919 audit comparisons, two full audits, .168891 CPU s; early
four screening pairs + 449 audit comparisons, one full audit, .085700 CPU s.
Case 01: 21 audit comparisons per arm, three additional early checks, .013935
and .012348 CPU s. Both modes stayed within 0.4 s. Minimum free 47%, sampled
local RSS <=26128 KiB. Three focused tests and Ruff/IDE passed.

Scratch displays the case 01 route, actual hardware-blocked case 02 branch,
and the other branch's recorded overlap point as a separate view (its prefix
was not retained). No solve replay or native body. Evidence:
`artifacts/verification/sequence-gym-tight/`.

### Witnessed straight hardware sub-pass

One retained case-02 branch, no fresh-layout or native credit. The strict
witness is on logical S2, 12.5% along the run, inside the A proxy. Holding
both caps and all four bend parameters fixed, `straight_hardware.py` checks
whether the slot can vanish or both complete straight caps can be moved to
one outside side of a proxy axis. The alternatives constrain the length
solve; they do not certify all material or rule out oblique separations.

One feasible allocation was found at the 128-vertex cap; the final box-axis
side was not exhaustively enumerated. The rebuilt branch closed the ordered
caps, passed all self-contact (166 pairs) and both proxy checks (18 cells
besides the 12-cell witness). CPU .032366 s, wall .033750 s, 54% free at launch,
17920 KiB peak sampled local RSS. The path grows from 56.850932 to 136.928459 mm
(+80.077527 mm), so this proves a clearance move exists, not that fixed bends
give a practical length or that no shorter move exists. No native or ending
qualification. Scratch comparison overlays original orange with reallocated
blue. Two focused tests and Ruff/IDE passed; no active solver change.

### Witness-derived exit steering

One retained case-02 diagnostic after the user asked to try changing the
exit heading. At the witnessed station 4.565578 mm from S2 start, the
closest face-directed heading with the original section's projected reach
requires 2.498286 mm signed displacement (31.765063° turn). That is a
prediction at a fixed run origin; both exact rotation groups were then
re-factored through the predicted frame with fixed real connectors.

The chosen orientation yielded no nonnegative closing allocation in the
unchecked shortest-travel solve (10 vertices). The hardware-constrained
allocation test spent the remaining 118 vertices and produced no option;
its final side was incomplete. No new closed geometry or native attempts,
no contact/terminal audits of a new shape and no automatic alternate turn.
.011340 CPU s/.011341 wall, 55% free at launch, sampled RSS <=18016 KiB.
Two focused tests and lint/format/IDE passed. The unchanged long reference
remains the only named-clear branch from this case. Clearance aiming alone
did not preserve reachability; use both constraints in choosing the heading
before proposing more geometry. Receipts: `sequence-gym-tight/exit-steering-*.json`.

### Fixed-angle minimum movement

Reverted the experiment to the original case-02 orange route. No steering
angle, crease, radius, fold order or connector pose changed. The fixed
closure equations leave two straight-travel freedoms. Minimized the largest
rigid bend displacement, with total length used on ties. The conservative
straight enclosure and finite box admit 30 directed separating sides,
including edge cross-products, plus absent S2. Checked 51 boundary lines;
the planning enclosure uses a 0.01 mm stand-off on its separating axis.

The smallest-movement enclosure option was also the first full audit pass:
73.080194 mm total versus 56.850932 mm blocked original and 136.928459 mm
prior clear reallocation. Actual bend moves 0/3.441524/3.267079/4.931647 mm.
Ordered caps, self-contact (154 pairs) and both connector proxies (42 cells)
passed. CPU .027430 s, wall .028960 s, 56% free at launch, RSS <=18672 KiB.
This is the minimum of the checked enclosure model, not an unrestricted
minimum for the lobed profile or the shortest possible ribbon. One retained
case, zero fresh layouts or native builds. Scratch overlay uses original
orange, new blue and fixed green boxes. Receipts in `sequence-gym-tight/`
and `sequence-minimum-display/`; exact executed source archived before formatting.

### Measure correction at the offending straight

Same retained case and fixed bends. Minimized the larger displacement at the
two caps of S2 and bounded every bend by the previous clear route's
4.931647 mm maximum shift. Straight fractional-station displacement is affine
between its cap displacements. The remote guard clips the existing planar
boundary searches with centered quadratic bounds. No angular changes,
added budgets, native attempts or fresh cases.

A setup path typo stopped before any allocation; corrected only the input
path. The one measured solve considered 31 separating alternatives and
51 lines. It returned the exact same 73.080194 mm route as the whole-route
objective. Local S2 movement 3.441524 mm, max bend movement 4.931647 mm,
added cable 16.229262 mm. Same cap/self-contact/both hardware checks pass
(154 pairs, 42 hardware cells after the original 12 witness cells).
.025337 CPU s/.026571 wall; 53% free at launch, RSS <=18416 KiB.
Three focused tests, including an analytical case where a remote bend bound
changes the local optimum. No improvement demonstrated on this fixture; it
does distinguish the local correction from remote movement. Viewer still
shows the identical route. Receipts: `sequence-gym-tight/feature-shift-*.json`.

### Fresh feature-movement comparison

Five tight separated-cubicle layouts frozen. First fresh case evaluated,
four unattempted under the frozen first-unresolved stop, zero native or
whole-ribbon qualification. The first N4 case had no accepted discovery
route; the retained S2 witness was inside A. The whole-route reallocation
passed named checks (154 added pairs, 48 added hardware cells), with
73.441710 mm total / +16.487281 mm cable, 3.470260 mm local S2 movement and
5.030407 mm maximum bend movement.

The local mode considered the same 31 alternatives and 51 boundary lines
but returned no option at that exact 5.030407 mm bound. The checked whole-
route solution is already a feasible incumbent for this problem, so this
cannot be a geometric infeasibility result. The precise arithmetic failure
is unisolated. Preserve the original local outcome, then test retention of
the checked incumbent and boundary handling before a new frozen cohort.
Discovery .153922 CPU s; whole .021998; local .001008 with no audit.
Min free 54%, RSS <=26832 KiB; four focused tests passed. No retries or
production change. Receipts: `sequence-feature-cohort/`.

### Retain the verified route and protect the opposite connector

`feature_refinement.py` begins with a checked immutable incumbent. A
local trial replaces it only after a smaller local shift and a fresh cap,
self-contact and both-hardware certificate. When a shorter local trial
witnesses an opposite-box collision on a matching straight, one additional
solve keeps the original separator and adds the verified incumbent's
opposite separator. Same 61 boundary-line and four-audit pools; no new
angular variables or fallback geometry. If the second straight or a
reference separator is unsupported, retain the audited route.

An analytical two-box control puts the single-box correction inside the
second box and independently checks that the coupled allocation clears both.
Separate analytical retention test checks identical incumbent identity and
zero duplicate audits. Five focused tests passed.

Fresh follow-up: five layouts evaluated, zero native/complete qualification.
Two passed trunk discovery without a supported hit; two had unresolved
discovery (N5 contact proof unresolved; crossed N3 self-penetration), and no
matching connector-straight witness. The N4 connector-hit route passed after
whole-route reallocation at 73.427548 mm, 3.453779 mm local and 4.980148 mm
maximum bend shift. Local refinement kept the exact verified route (no
smaller option, no repeat audit), .001451 CPU s. Discovery .156421 CPU s and
whole correction .023099 CPU s for that layout. No selected geometry improved
and opposite-connector recovery was not triggered in the gym. Min sampled
free 54%, RSS <=27056 KiB; no source promotion. Receipts:
`artifacts/verification/sequence-feature-retention/`.

### Cycle until opposite-connector activation

Requested trigger search: 64 fresh tight outward/crossed gym layouts,
unchanged solver, no retries. All 64 evaluated within 6.845 s aggregate;
zero trigger invocations, no hard stops, zero native attempts. The normal
planner found 23 routes passing the named trunk checks. Seventeen cases
presented an eligible straight hardware witness; 13 had a verified
whole-route correction and reached local refinement. Four lacked a
verified incumbent. The local optimizer returned six allocation options
in total but none strictly improved the incumbent's local movement, so
zero fresh local trials reached the full audit. The block was before
opposite-connector checking, not evidence that B could never collide.
Max discovery/correction/local CPU .281904/.106176/.001482 s; min free
52%, RSS <=39680 KiB. Ruff and IDE clean. Receipts:
`artifacts/verification/sequence-connector-trigger/`.

### Broader activation search

256 new outward/crossed gym layouts frozen with varying spacing, both rolls,
diameter and N1–8. First opposite-connector invocation at case 231 (N4,
1.5 mm diameter, A roll 76°, B roll 74°), then stopped: 231 evaluated and
25 unattempted. Thirty-two supported straight hits, 23 verified incumbents,
and two cases that audited a strictly smaller local option. One invoked the
opposite-connector solve and selected an improved route after two hardware
rejections. The receipt establishes activation and later improvement; it
does not identify which candidate came from the coupled solve.

Case 231 local movement 1.733010 → 1.402576 mm, maximum bend shift stayed
1.733010 mm, length 91.928792 → 91.665620 mm. Same ordered caps, self-contact
and both hardware checks passed. Discovery/whole/local CPU
.161093/.089158/.066945 s. Aggregate wall 18.519 s, min free 49%, peak sampled
RSS 78752 KiB. No native construction, endings or complete-ribbon credit.
Receipts: `artifacts/verification/sequence-connector-trigger-broad/`.

### Second activation search

Same broad recipe and unchanged solver on 256 newly reserved distinct
inputs. All evaluated; no second opposite-connector invocation. 34
supported straight hits, 25 verified incumbents, nine without a verified
correction. Two local full audits rejected hardware intrusion; the
opposite-box correction did not activate. No fresh native attempts.
Wall 19.934 s, min free 47%, max RSS 78304 KiB. Max per-stage CPU
.352718 discovery/.171531 whole/.113517 local. Case 231 display unchanged.
Receipts: `artifacts/verification/sequence-connector-trigger-second/`.

### Second observed activation

Two unchanged-recipe reservations: the first new cohort evaluated 256
without activation (38 eligible straight hits, 25 verified incumbents,
three local hardware rejections); the next stopped at its second layout,
crossed N1. Total 258 additional evaluated, 254 unattempted, no retries or
native attempts. Crossed N1 triggered opposite-box protection and finished
with a route passing the same audits. Local displacement and max bend shift
both 9.978593 → 8.299533 mm; full length 64.021700 → 58.660558 mm versus
32.160640 mm blocked original. Local .135013 CPU s, prior whole .139540;
discovery .077861. Three local hardware rejections preceded the passing
choice. As before, the aggregate log does not uniquely identify which
candidate came from the coupled solve. Aggregate cohort walls 20.372 s and
3.397 s, minimum free 51%, max RSS 78096 KiB. The second result is shown
in the scratch project (purple whole, cyan improved, green exact boxes);
no missing rejected geometry was reconstructed. Receipts:
`sequence-connector-trigger-third/`, `sequence-connector-trigger-fourth/`,
and `sequence-trigger-second-display/` under `artifacts/verification/`.

### Replay of all 54 archived campaign failures

User-authorized selected rerun of all 54 original 3368 failures, one immutable
attempt each, exact archived targets. Experimental early-overlap planning and
fixed-angle hardware/local repair first; maintained advisory tiny-face path
only if unresolved. The original complete ending and longitudinal numerical
checks run under the same 10 s case watchdog. The maintained fallback uses
its ordinary current limits, not the original selective .8 CPU/6-action
exception. Zero native attempts, complete physical qualification, or fresh
credit; original 2100 first-attempt results unchanged.

31/54 numerical recoveries: 20 experimental discovery, eight fixed-angle
repair, three advisory fallback. All six previous native-support category
recoveries preserved; 25 additional recoveries. Remaining 21 unresolved
trunks and two wall stops. Early screening pruned 23 placements across 19
cases; zero opposite-connector invocations. Eight advisory warnings across
five cases; no merge-safe optional texture validation. Total 125.974 s wall,
121.016 CPU s, min sampled 57% system free, 113600 KiB sampled RSS; 965
sources pinned. Five focused tests and adapter Ruff/IDE passed. Per-case
reports under `artifacts/verification/replay-original-54/`.

### Fresh 2,100-layout benchmark — completed

User requested a new first-attempt tally. Reserved 2,100 unique layouts and
21 fresh seeds before the first solve. Same original broad random population
and numerical pass criterion (trunk, every ending, and the longitudinal
material bound), with the exact frozen combined constructor from the
54-case replay. No native/full physical credit, retries or tuning.

All 2,100 started and collected: 2,021 numerical passes (96.24%), 76 unresolved
trunks, two case wall stops and one material span stop. Original first attempt:
2,046/2,100 (97.43%). Difference −25 passes / −1.19 percentage points. Methods
selected: 1,133 experimental discovery passes, 125 fixed-angle repair passes,
763 advisory fallback passes of 842 fallback layouts. Early screen pruned
645 placements across 471 layouts. Selection into fallback and the historical
deferred recovery budget difference rule out attributing the rate change to
one method in isolation. Zero native attempts, no retries or hard stop.

Wall 6,157.833 s, CPU 5,975.550 s, min observed free 29%, maximum sampled
process RSS 111184 KiB. The original fixed 10 s per-case/21-batch scope held.
Authority: `artifacts/verification/fresh-combined-2100/` plan, progress,
21 batch reviews and final summary. All archived results preserved.

### Matched advisory-only comparison

The completed benchmark supplies the combined outcome for 79 failures and
one deterministic passing control per batch (21 controls). Replayed just
the advisory constructor on identical archived target bytes, using the
same constructor, advisory gate, 10 s case watchdog and current deferred
recovery limits as the combined fallback. No retries, fresh credit, native
attempts, or full physical checks. All 100 paired in 156.487 s; min free
48%, peak RSS 113232 KiB. Results: 20 both pass, 75 neither, four advisory
only (576, 890, 1372, 2071), one combined only (1614; first experimental
discovery). Enriched sample is not an overall rate estimate.

Combined fallback on all four advisory-only cases ended deferred construction
at `phase_budget` (.400053–.427826 CPU s); advisory alone accepted that stage
in .326825–.394315 CPU s. All finished their combined attempts below one
second elapsed; the 10 s watchdog did not cause these misses. Three consumed
the combined 2048-pair pool; case 890 used 660 pairs in both runs and crossed
the CPU boundary. The journals show stage sensitivity and different paths,
not uniquely whether preprocessing, timing variability, or approach selection
caused it. Historic .8 CPU/6-action exception remains a separate difference.
Receipts: `artifacts/verification/fresh-2100-paired/`.
