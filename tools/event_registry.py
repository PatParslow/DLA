"""The event types of Volume 5 (docs/05-interfaces), with category, producers,
default subscribers, routing and default disclosure.

validate_events.py checks Volume 5's examples against this registry and the
registry against Volume 5's headings, so a type added to one and not the other
is reported. Run this module directly to print the subscription table rows of
Volume 5, chapter 8.
"""
ES,AG,PS,AU,PG,IS,MB,MS,TS,GS,DS,RS,IDS,CS,FG=("event-service","agenda-service","policy-service","audit-service",
 "perception-gateway","interaction-service","model-broker-service","model-service","trust-service","goal-service",
 "discovery-service","reflection-service","identity-service","community-service","federation-gateway")
ALL=[ES,AG,PS,AU,PG,IS,MB,MS,TS,GS,DS,RS,IDS,CS,FG]
ANY="any"
# type: (chapter, category, producers, subscribers(excluding audit-service which gets all), routing note, disclosure)
R={}
def e(ch,t,cat,prod,subs,disc,route=""):
    R[t]=dict(ch=ch,cat=cat,prod=prod,subs=subs,disc=disc,route=route)
# ---- chapter 3 substrate
e(3,"EventLogInitialised","state",[ES],"every service","internal")
e(3,"SchemaVersionRegistered","state",[ES,MS,MB,FG],[ES,PG,MB,MS,RS,FG],"internal")
e(3,"SubscriptionChanged","state",[ES],[ES],"internal")
e(3,"ServiceStarted","observation",[ANY],[ES,AG,IDS],"internal")
e(3,"ServiceStopped","observation",[ANY],[ES,AG,IDS],"internal")
e(3,"SnapshotRequested","state",[ES],"every service","internal")
e(3,"SnapshotPartWritten","observation",[ANY],[ES],"internal")
e(3,"SnapshotTaken","state",[ES],[ES,AG],"internal")
e(3,"RollbackPerformed","state",[ES],"every service","internal")
e(3,"CompactionPerformed","state",[ES],[ES,PS],"internal")
# agenda
e(3,"AgendaItemRequested","observation",[ANY],[AG],"internal")
e(3,"AgendaItemScheduled","state",[AG],[AG],"internal")
e(3,"AgendaItemDispatched","state",[AG],[AG],"internal","owner_service")
e(3,"AgendaItemCompleted","observation",[ANY],[AG],"internal")
e(3,"AgendaItemCancelled","state",[AG],[AG],"internal","owner_service")
e(3,"BudgetExceeded","state",[AG],[AG,MB,IDS],"internal")
# observations
e(3,"UtteranceReceived","observation",[IS,PG],[PG,IS],"personal")
e(3,"ResponseDelivered","observation",[IS],[AG,IS,MS,RS],"personal")
e(3,"ResourceIngested","observation",[PG],[PG,MS],"public")
e(3,"InteractionOutcomeObserved","observation",[IS,PG],[AG,DS,RS,IDS],"personal")
e(3,"ActivityStarted","observation",[IS,PG,DS,RS,FG],[MS,RS,IDS,CS],"community")
e(3,"ActivityEnded","observation",[IS,PG,DS,RS,FG],[MS,RS,IDS,CS],"community")
e(3,"ParticipationObserved","observation",[PG,IS,FG],[CS],"personal")
e(3,"ContractChecked","observation",[ANY],[MB,RS],"internal")
e(3,"ExternalSignalReceived","observation",[PG,IS],[PG],"community")
# ---- chapter 4 proposals and epistemic
PROPOSAL_WATCH=[RS]
e(4,"ClaimProposed","proposal",[PG,IS,DS,RS,IDS,CS,PS,FG,MS],[MS,RS],"public")
e(4,"EvidenceProposed","proposal",[PG,IS,DS,RS,IDS,CS,FG,MS],[MS,RS],"public")
e(4,"StanceProposed","proposal",[PG,IS,DS,RS,CS,FG],[RS],"personal","holder: identity-service unless holder is the self element")
e(4,"RelationshipProposed","proposal",[PG,IS,DS,RS,CS,FG,MS],[RS],"public","rel_kind: model-service or identity-service")
e(4,"ConceptProposed","proposal",[PG,DS,CS,FG,MS],[MS,RS],"public")
e(4,"ClaimClassificationProposed","proposal",[RS,IDS,GS,AU],[MS],"public")
e(4,"ContradictionProposed","proposal",[RS,PG,IS,DS,FG],[RS],"public")
e(4,"ProposalRejected","state",[MS,TS,GS,DS,RS,IDS,CS,PS],[RS],"internal","proposer; model-broker-service when the proposal cites model calls")
e(4,"ClaimRecorded","state",[MS],[PS,MS,GS,DS,RS,IDS],"public","proposer")
e(4,"ClaimRevised","state",[MS],[PS,MS,GS,DS,RS,IDS],"public")
e(4,"ClaimClassified","state",[MS],[MS,DS,RS,IDS],"public")
e(4,"ClaimRetired","state",[MS],[AG,PS,MS,GS,DS,RS,IDS],"public")
e(4,"ConfidenceUpdated","state",[MS],[MS,GS,DS,RS,IDS],"public")
e(4,"EvidenceAttached","state",[MS],[MS,DS,RS,IDS],"public","proposer")
e(4,"EvidenceRejected","state",[MS],[MS,TS,DS,RS,IDS],"public","proposer")
e(4,"BeliefCreated","state",[RS],[DS,RS,IDS],"public")
e(4,"BeliefRevised","state",[RS],[DS,RS,IDS],"public")
e(4,"StanceRecorded","state",[IDS],[DS,RS,IDS,CS],"personal","proposer")
e(4,"StanceRevised","state",[IDS],[DS,RS,IDS,CS],"personal")
e(4,"ContradictionDetected","state",[RS],[MS,DS,RS,IDS],"public","proposer")
e(4,"ContradictionResolved","state",[RS],[MS,TS,DS,RS,IDS],"public")
e(4,"ConceptRecorded","state",[MS],[PG,MS,TS,DS,RS,CS],"public","proposer")
e(4,"RelationshipChanged","state",[MS,IDS],[MS,TS,DS,IDS,CS],"public","proposer")
e(4,"EntityRevised","state",[MS,IDS,FG],[PG,IS,MS,TS,IDS,CS],"public")
# ---- chapter 5 trust goals discovery
e(5,"TrustAssignmentProposed","proposal",[AU,IS,PS],[TS,RS],"internal")
e(5,"TrustObserved","observation",[IS,MS,DS,RS,CS,FG],[TS],"internal")
e(5,"TrustRevised","state",[TS],[PS,MS,TS,DS,RS,IDS,CS,FG],"internal")
e(5,"TrustPropagated","state",[TS],[MS,TS,DS,RS,FG],"internal")
e(5,"TrustReviewed","state",[TS],[MS,TS,DS,RS],"internal")
e(5,"TrustAssigned","state",[TS],[MS,TS,DS,RS,IDS,FG],"internal","proposer")
e(5,"GoalProposed","proposal",[PG,IS,DS,RS,IDS],[GS],"personal")
e(5,"GoalAdopted","state",[GS],[AG,GS,DS,RS,IDS],"personal","proposer")
e(5,"GoalRevised","state",[GS],[AG,GS,DS,RS,IDS],"personal")
e(5,"GoalSuspended","state",[GS],[AG,GS,DS,RS,IDS],"personal")
e(5,"GoalSatisfied","state",[GS],[AG,GS,DS,RS,IDS],"personal")
e(5,"GoalAbandoned","state",[GS],[AG,GS,DS,RS,IDS],"personal")
e(5,"QuestionProposed","proposal",[PG,IS,RS,FG],[DS],"personal")
e(5,"QuestionRaised","state",[DS],[IS,GS,DS,IDS],"personal","proposer")
e(5,"QuestionAnswered","state",[DS],[IS,DS,IDS],"personal")
e(5,"QuestionWithdrawn","state",[DS],[IS,DS,IDS],"personal")
e(5,"QuestionReopened","state",[DS],[IS,DS,IDS],"personal")
e(5,"GapIdentified","state",[DS],[AG,GS,DS,IDS],"public")
e(5,"GapRevised","state",[DS],[AG,GS,DS,IDS],"public")
e(5,"GapResolved","state",[DS],[AG,GS,DS,RS,IDS],"public")
e(5,"GapAccepted","state",[DS],[AG,GS,DS,IDS],"public")
e(5,"InvestigationPlanned","state",[DS],[AG,DS,RS],"internal")
e(5,"InvestigationStarted","state",[DS],[AG,DS],"internal")
e(5,"InvestigationPaused","state",[DS],[AG,DS],"internal")
e(5,"InvestigationStepCompleted","state",[DS],[AG,DS,RS],"internal")
e(5,"InvestigationCompleted","state",[DS],[AG,GS,DS,RS,IDS],"internal")
e(5,"InvestigationAbandoned","state",[DS],[AG,DS,RS],"internal")
e(5,"MethodRegistered","state",[DS],[MS,TS,DS],"public")
e(5,"MethodRevised","state",[DS],[MS,TS,DS],"public")
# ---- chapter 6 reflection identity community
e(6,"ReviewCompleted","state",[MS,TS,GS,DS,RS,IDS,CS,PS],[AG,RS],"internal","producer")
e(6,"SelfPredictionMade","state",[RS],[AG,RS,IDS],"internal")
e(6,"SelfPredictionChecked","state",[RS],[RS,IDS],"internal")
e(6,"IdentityRevisionProposed","proposal",[RS,IS,PG,CS],[IDS],"internal")
e(6,"IdentityRevised","state",[IDS],[IS,RS,IDS],"internal")
e(6,"LearnerModelRevised","state",[IDS],[IS,DS,IDS],"personal")
e(6,"LearnerModelContested","observation",[IS],[RS,IDS],"personal")
e(6,"PersonProposed","proposal",[PG,IS,CS,FG,MS],[IDS],"personal")
e(6,"PersonRecorded","state",[IDS],[PG,IS,PS,MS,TS,IDS,CS],"personal","proposer")
e(6,"OrganisationRecorded","state",[IDS],[PG,MS,TS,IDS,CS],"public","proposer")
e(6,"RoleInferred","state",[IDS],[IS,TS,IDS,CS],"personal")
e(6,"CommunityProposed","proposal",[CS,FG],[CS],"community")
e(6,"CommunityDetected","state",[CS],[IS,PS,TS,DS,IDS,CS],"community")
e(6,"CommunityRevised","state",[CS],[IS,PS,TS,DS,IDS,CS],"community")
e(6,"CommunityDissolved","state",[CS],[IS,PS,TS,DS,IDS,CS],"community")
e(6,"ParticipationRevised","state",[CS],[IS,TS,IDS,CS],"personal")
# ---- chapter 7 lm privacy federation
e(7,"ModelCallRequested","observation",[PG,IS,MS,DS,RS],[MB],"internal")
e(7,"ModelCallCompleted","observation",[MB],[MB],"internal","requester")
e(7,"EscalationRequested","observation",[MB],[AG,MB],"internal")
e(7,"EscalationApproved","state",[MB,AU],[AG,MB],"internal")
e(7,"EscalationDenied","state",[MB,AU],[MB],"internal")
e(7,"EscalationCompleted","observation",[MB],[AG,MB],"internal")
e(7,"PrivacyRequestReceived","observation",[IS,FG],[PS],"personal")
e(7,"ConsentRecorded","state",[PS],[PG,IS,PS,MB,IDS,CS],"personal")
e(7,"ConsentWithdrawn","state",[PS],[PG,IS,PS,MB,IDS,CS],"personal")
e(7,"DisclosureGranted","state",[PS],[IS,PS,IDS,FG],"personal")
e(7,"DisclosureRevoked","state",[PS],[IS,PS,IDS,FG],"personal")
e(7,"ErasureRequested","state",[PS],"every service","personal")
e(7,"ErasureCompleted","state",[PS],"every service","internal")
e(7,"RetentionApplied","state",[PS],[ES,PS,MB,MS,TS,DS,IDS,CS],"internal")
e(7,"FreezeRequested","observation",[RS,PS],[AU],"internal")
e(7,"LearningFrozen","state",[AU],[ES,RS,IDS],"internal")
e(7,"LearningUnfrozen","state",[AU],[ES,RS,IDS],"internal")
e(7,"HeldProposalsReleased","state",[AU],[ES,RS],"internal","owners of the listed proposals")
e(7,"HeldProposalsDiscarded","state",[AU],[ES,RS],"internal","owners and producers of the listed proposals")
e(7,"RollbackRequested","state",[AU],"every service","internal")
e(7,"ReviewerDecisionRecorded","state",[AU],[],"internal","applies_to")
e(7,"PeerDiscovered","state",[FG],[IS,PS,TS,IDS,FG],"internal")
e(7,"PeerTrustNegotiated","state",[FG],[PS,TS,FG],"internal")
e(7,"FederatedMessageSent","observation",[FG],[PS,IDS,FG],"internal")
e(7,"FederatedMessageReceived","observation",[FG],[RS,FG],"internal")
e(7,"AttestationIssued","state",[FG],[TS,FG],"internal")
e(7,"AttestationRevoked","state",[FG],[TS,FG],"internal")

ADDITIONS={"CompactionPerformed","EntityRevised","QuestionReopened","GapRevised","InvestigationPaused"}
R["StanceProposed"]["route"]="holder: identity-service for a person, reflection-service for the self element, community-service for a Community"
R["StanceRecorded"]["prod"]=[IDS,CS]; R["StanceRevised"]["prod"]=[IDS,CS]
e(7,"IdentityTransitionRecorded","state",[FG],[TS,IDS,FG],"internal")
e(7,"DisclosureClassRaised","state",[PS],[IS,PS,MS,IDS,FG],"internal","owner of the element")
ADDITIONS|={"IdentityTransitionRecorded","DisclosureClassRaised"}

if __name__=="__main__":
    order=[ES,AG,PS,AU,PG,IS,MB,MS,TS,GS,DS,RS,IDS,CS,FG]
    from collections import Counter
    print(len(R),"types", Counter(v['ch'] for v in R.values()))
    for ch in (3,4,5,6,7):
        for t,v in R.items():
            if v['ch']!=ch: continue
            subs=v['subs'] if isinstance(v['subs'],str) else ", ".join(s for s in order if s in v['subs'])
            if v['route']: subs=(subs+"; " if subs else "")+"routed: "+v['route']
            prod=", ".join(v['prod']) if v['prod']!=[ANY] else "any service"
            print(f"| `{t}` | {v['cat']} | {prod} | {subs} |")
