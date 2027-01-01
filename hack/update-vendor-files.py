#!/usr/bin/env python3
"""Writes the vendor's definitions and webhooks into the vm-operator chart.

usage: update-vendor-files.py MANIFEST CHART_DIR [--accept-new-manifest]

MANIFEST is VM Operator's complete manifest as published by Cluster API Provider vSphere:
https://raw.githubusercontent.com/kubernetes-sigs/cluster-api-provider-vsphere/v1.18.0/test/infrastructure/vm-operator/vm-operator-9.1.0.yaml
Only its definitions and webhooks are used. The image it names is for that project's own tests and is never used.
The files are written as the vendor made them, with the one change in CHANGED. Addresses and certificates are filled in by the
chart's templates. A kind or webhook that this script doesn't know stops it: then somebody has to read what it does.
"""
import hashlib, pathlib, sys
import yaml

MANIFEST_SHA256 = "af99ab26cf354a0b1b61ef5823b5f0af3102baf1b26ca1c557ed76807b03dc39"
KEEP = """
availabilityzones.topology.tanzu.vmware.com zones.topology.tanzu.vmware.com
clustercontentlibraryitems.imageregistry.vmware.com contentlibraryitems.imageregistry.vmware.com
cnsnodevmattachments.cns.vmware.com cnsregistervolumes.cns.vmware.com
storagepolicyquotas.cns.vmware.com storagepolicyusages.cns.vmware.com storagepolicies.infra.vmware.com
clustervirtualmachineimages.vmoperator.vmware.com virtualmachineimages.vmoperator.vmware.com
virtualmachines.vmoperator.vmware.com virtualmachineclasses.vmoperator.vmware.com virtualmachineclassinstances.vmoperator.vmware.com
virtualmachinepublishrequests.vmoperator.vmware.com virtualmachineservices.vmoperator.vmware.com
virtualmachinesetresourcepolicies.vmoperator.vmware.com virtualmachinewebconsolerequests.vmoperator.vmware.com
webconsolerequests.vmoperator.vmware.com virtualmachinesnapshots.vmoperator.vmware.com virtualmachineimagecaches.vmoperator.vmware.com
""".split()
# Their switches are off in the chart, so the operator never reads them.
LEAVE_OUT = """
computepolicies.vsphere.policy.vmware.com policyevaluations.vsphere.policy.vmware.com tagpolicies.vsphere.policy.vmware.com
contentlibraryproviders.vmoperator.vmware.com contentsourcebindings.vmoperator.vmware.com contentsources.vmoperator.vmware.com
encryptionclasses.encryption.vmware.com networkinterfaces.netoperator.vmware.com
virtualmachineclassbindings.vmoperator.vmware.com virtualmachinegroups.vmoperator.vmware.com
virtualmachinegrouppublishrequests.vmoperator.vmware.com virtualmachinereplicasets.vmoperator.vmware.com
""".split()
# On VMware's platform another operator writes the status of these records. Here the chart writes it, and Helm can only write a
# status that isn't a subresource.
CHANGED = "clustercontentlibraryitems.imageregistry.vmware.com"
WEBHOOKS = """
default.mutating.virtualmachine.v1alpha5.vmoperator.vmware.com
default.validating.virtualmachine.v1alpha5.vmoperator.vmware.com
default.validating.virtualmachineclass.v1alpha5.vmoperator.vmware.com
default.validating.virtualmachinepublishrequest.v1alpha5.vmoperator.vmware.com
default.validating.virtualmachineservice.v1alpha5.vmoperator.vmware.com
default.validating.virtualmachinesetresourcepolicy.v1alpha5.vmoperator.vmware.com
default.validating.virtualmachinewebconsolerequest.v1alpha5.vmoperator.vmware.com
default.validating.webconsolerequest.v1alpha1.vmoperator.vmware.com
""".split()
# Switched off in the operator, or (volume claims) would stop every volume claim of the cluster while the operator is down.
WEBHOOKS_LEFT_OUT = """
default.mutating.virtualmachinegroup.v1alpha5.vmoperator.vmware.com
default.mutating.virtualmachinegrouppublishrequest.v1alpha5.vmoperator.vmware.com
default.mutating.virtualmachinereplicaset.v1alpha5.vmoperator.vmware.com
default.mutating.virtualmachinesnapshot.v1alpha5.vmoperator.vmware.com
default.validating.persistentvolumeclaim.vmoperator.vmware.com
default.validating.virtualmachinegroup.v1alpha5.vmoperator.vmware.com
default.validating.virtualmachinegrouppublishrequest.v1alpha5.vmoperator.vmware.com
default.validating.virtualmachinereplicaset.v1alpha5.vmoperator.vmware.com
default.validating.virtualmachinesnapshot.v1alpha5.vmoperator.vmware.com
""".split()
HEAD = "# From VM Operator, Copyright Broadcom, Apache License 2.0. Written by hack/update-vendor-files.py, don't edit.\n"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        sys.exit(__doc__)
    raw = pathlib.Path(args[0]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != MANIFEST_SHA256 and "--accept-new-manifest" not in sys.argv:
        sys.exit("this isn't the manifest that was read and tested; see docs/update.md")
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    docs = [d for d in yaml.load_all(raw, loader) if d]
    crds = {d["metadata"]["name"]: d for d in docs if d["kind"] == "CustomResourceDefinition"}
    hooks = {w["name"]: (d["kind"], w) for d in docs if d["kind"].endswith("WebhookConfiguration") for w in d["webhooks"]}
    for what, found, known in (("definition", set(crds), set(KEEP + LEAVE_OUT)), ("webhook", set(hooks), set(WEBHOOKS + WEBHOOKS_LEFT_OUT))):
        if found != known:
            sys.exit(f"{what}: new {sorted(found - known)}, gone {sorted(known - found)}")
    files = pathlib.Path(args[1]) / "files"
    (files / "crds").mkdir(parents=True, exist_ok=True)
    for old in (files / "crds").glob("*.yaml"):
        old.unlink()
    for name in KEEP:
        crd = crds[name]
        crd.pop("status", None)
        crd["metadata"] = {"name": name, "annotations": {k: v for k, v in (crd["metadata"].get("annotations") or {}).items() if k.startswith("controller-gen.")}}
        if name == CHANGED:
            for version in crd["spec"]["versions"]:
                if version.pop("subresources", None) != {"status": {}}:
                    sys.exit(f"{name}: no status subresource to remove, read the new definition")
        text = HEAD + ("# Changed: the status is no subresource, because the chart writes it.\n" if name == CHANGED else "")
        (files / "crds" / f"{name}.yaml").write_text(text + yaml.safe_dump(crd, sort_keys=False, width=1000))
    out = {"mutating": [], "validating": []}
    for name in WEBHOOKS:
        kind, hook = hooks[name]
        hook["path"] = hook.pop("clientConfig")["service"]["path"]
        out["mutating" if kind.startswith("Mutating") else "validating"].append(hook)
    (files / "webhooks.yaml").write_text(HEAD + yaml.safe_dump(out, sort_keys=False))
    print(f"{len(KEEP)} definitions, {len(WEBHOOKS)} webhooks")


main()
