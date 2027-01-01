---
type: Reference
title: Rights of the operator
description: What the operator may do in the cluster, compared with the vendor's manifest.
resource: vm-operator
tags: [krateo, vmware, rights]
timestamp: 2027-01-01T00:00:00+00:00
---
# Rights

The vendor's manifest gives all rights for the whole cluster. Here writing is limited to the namespaces in the list.

| | Vendor's manifest | This blueprint |
|---|---|---|
| Secrets | read in the whole cluster | read in its own namespace |
| ConfigMaps | all, whole cluster | read in its own namespace and in `kube-system` |
| Definitions (CRDs) | create, change, delete | none |
| Volume claims | create, change, delete | read |
| Services, endpoints | create, change, delete | read |
| Deployments | change | none |
| Machines and their kinds | all, whole cluster | read in the whole cluster, change in the listed namespaces |
| Zones, storage usage | change, whole cluster | read in the whole cluster, change in the listed namespaces |
| Image records | all, whole cluster | read, change. Images belong to the whole cluster |
| Images | all, whole cluster | read, create, change |
| Networks, encryption, policies, VMware's other services | yes | none |
| Events | all | create, change |

Reading covers the whole cluster because the operator can watch either one namespace or all. Two consequences: it doesn't create Services for machines
(`VirtualMachineService`), and login data for a machine can't come from a Secret. The blueprint `vmware-virtual-machine` needs neither.

A second account, `vmware-system-vmop-cleanup`, is used only when the operator is deleted. It may read machines and delete zones and image records.
