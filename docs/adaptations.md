---
type: Architecture
title: Adaptations
description: What the vm-operator blueprint does differently from VMware's own platform, and which of it stays for good.
resource: vm-operator
tags: [krateo, vmware, architecture]
timestamp: 2027-01-01T00:00:00+00:00
---
# Adaptations

VM Operator expects VMware's platform around it. An ordinary cluster has none of that, so the blueprint stands in for it. The operator's own code is not
changed. **All of these stay for good**, because VMware designs for its own platform:

| VMware's platform | Here |
|---|---|
| vCenter writes address, login and placement into the cluster | the form and a Secret |
| a ConfigMap `wcp-cluster-capabilities` in `kube-system`; the operator exits without it | the chart writes it, with one entry |
| zones, a storage class, a quota and a usage record per namespace | the chart writes them for each namespace in the list. The quota is zero: only its presence counts |
| another operator, not published, lists the content library | the form lists the images, and the chart writes their records **including the status**. For that, one definition (`clustercontentlibraryitems`) has no status subresource here |
| software-defined networks | networks by name (`NETWORK_PROVIDER=NAMED`), addresses by DHCP |
| changing the size is off | on (`FSS_WCP_VMSERVICE_RESIZE_CPU_MEMORY=true`) |
| the operator installs its own definitions | the chart does. The operator has no right to, or it would undo the change above. It logs one error about this at start |
| the operator checks every volume claim of the cluster | left out: otherwise nobody could create a volume claim while the operator is down |
| a storage quota service checks each machine | left out with the service |
| metrics proxy | left out: its image is no longer in its registry. Metrics stay inside the pod |

Also left out, with their definitions and webhooks: groups and sets of machines, snapshots as an offer, encryption classes, policies, local instance
storage, and volumes on machines. The disk of a machine is part of the machine.

## The image

The vendor's repository has tags but no published image. The only public image we found belongs to the tests of Cluster API Provider vSphere, and its
maintainers write that it is not designed for production use. So [image/Dockerfile](../image/Dockerfile) builds the vendor's release from its commit,
without changes, and [image.yaml](../.github/workflows/image.yaml) publishes it as `ghcr.io/krateo-blueprints/vm-operator`. The licence (Apache 2.0) allows building, hosting and passing on the image, as long as the licence and the notice go with it; they are
in `/licenses`. It grants no right to the vendor's trademarks and gives no warranty.
