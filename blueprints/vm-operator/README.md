# VM Operator for one vCenter

Installs VMware's open-source VM Operator 1.10.0, so that teams can order virtual machines with the blueprint
[`vmware-virtual-machine`](../vmware-virtual-machine). Order it **once per cluster, in the namespace `vmware-system-vmop`**. It serves one vCenter.

**Community software outside VMware's own platform: we know of no vendor support for running it this way.** Level: alpha, not tested with a
real vCenter ([what is open](../../docs/not-tested.md)).

## What must exist first

1. **cert-manager** in the cluster. It issues the certificate with which the Kubernetes API reaches the operator.
2. **The namespace and vCenter's login**, in a Secret. The form takes only its name:
   ```
   kubectl create namespace vmware-system-vmop
   read -r VC_USER; read -rs VC_PASSWORD
   kubectl -n vmware-system-vmop create secret generic vcenter-login --from-literal=username="$VC_USER" --from-literal=password="$VC_PASSWORD"
   ```
   Use an account of its own, with rights only in the folder, resource pool, network, datastores and content library used here. When you change the
   Secret, the operator takes the new login by itself.
3. **vCenter's certificate authority**, unless a public one signed the certificate:
   ```
   kubectl -n vmware-system-vmop create configmap vcenter-ca --from-file=ca.crt=vcenter-ca.pem
   ```
4. **In vCenter:** a folder and a resource pool for these machines, a storage policy, a network with DHCP whose name has only small letters, digits
   and hyphens, and a content library with OVF or OVA images that contain cloud-init and VMware Tools.

## The operator image

The vendor publishes none, so this repository builds one from the vendor's source without changes
([Dockerfile](../../image/Dockerfile)) and the blueprint uses it. If your cluster may only read your own registry, copy it there, or build it yourself,
and enter it with its digest:

```
docker build -t registry.example.com/vm-operator:v1.10.0 image/
docker push registry.example.com/vm-operator:v1.10.0
```

## Finding the ids

With VMware's `govc`, signed in to your vCenter:

| Field | Command |
|---|---|
| Datacenter | `govc find -i / -type d -name NAME` |
| Cluster | `govc find -i / -type c -name NAME` |
| Resource pool | `govc find -i / -type p -name NAME` |
| Folder | `govc find -i / -type f -name NAME` |
| Storage policy | `govc storage.policy.ls -json` |
| Library item and its version | `govc library.info -json /LIBRARY/ITEM` (`id`, `content_version`) |

The commands print `ResourcePool:resgroup-12`; enter the part after the colon.

## What you choose

| Field | Meaning |
|---|---|
| Operator image | only for your own copy, with its digest. Empty: the image of this repository |
| vCenter | address, port, name of the Secret with the login, name of the ConfigMap with the certificate authority |
| Where the machines go | datacenter, cluster, resource pool, folder, storage policy, network. All teams share them |
| Images | the name people enter, the library item, its version. **For every machine the operator accepts the licence terms inside the image by itself**, so offer only images whose terms you accept |
| Namespaces | where machines may be ordered. They must exist. The operator has write rights in these only |

The zones and images appear about a minute after the operator, when Krateo looks a second time: until then the cluster doesn't know their kinds.
With plain Helm, run `helm upgrade` once more.

```
kubectl -n vmware-system-vmop get deployment vmware-system-vmop-controller-manager
kubectl get clustervirtualmachineimages.v1alpha5.vmoperator.vmware.com
```

## Changing it later

- **A new network** holds for new machines. Existing ones keep theirs.
- **The storage policy** can't change while machines exist.
- **Taking a namespace off the list** is refused while it has machines: nobody could change or delete them any more.
- **A second order** of this blueprint in the cluster is refused.

## Who can order machines

Everybody who may create an order of `vmware-virtual-machine` in a listed namespace. Somebody with direct rights on the kinds of
`vmoperator.vmware.com` in such a namespace can go past the form, for example with larger sizes. Give those rights to nobody else. The resource pool in
vCenter is the limit that always holds.

## Deleting it

**While a virtual machine exists, the deletion waits**, and the operator keeps running. Delete the machines first; then it goes on by itself. It
removes the operator, its rights, zones, images and webhooks. Two things stay on purpose: the vendor's definitions (deleting a definition deletes
every object of its kind) and the Secret `webhook-server-cert`. Nothing in vCenter is deleted.

If the operator itself is broken, the clean-up can't finish, because only the operator can release zones and images. Repair it first.
