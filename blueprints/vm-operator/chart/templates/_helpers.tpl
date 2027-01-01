{{- define "vmop.selector" -}}
app.kubernetes.io/name: vm-operator
app.kubernetes.io/instance: {{ .Release.Name | trunc 63 | trimSuffix "-" }}
{{- end }}

{{- define "vmop.labels" -}}
{{ include "vmop.selector" . }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
helm.sh/chart: {{ printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/* The storage class that stands for the storage policy. The chart vmware-virtual-machine uses the same name. */}}
{{- define "vmop.storageClass" -}}vmware-vm-storage{{- end }}

{{/*
"yes" when the cluster serves a kind. The definitions come with this chart, so at the first install their kinds are unknown and the
objects of these kinds follow when Krateo compares again, about a minute later. Arguments: root, crd, api.
*/}}
{{- define "vmop.served" -}}
{{- $yes := .root.Capabilities.APIVersions.Has .api }}
{{- with lookup "apiextensions.k8s.io/v1" "CustomResourceDefinition" "" .crd }}
{{- range (.status | default dict).conditions }}
{{- if and (eq .type "Established") (eq .status "True") }}{{ $yes = true }}{{ end }}
{{- end }}
{{- end }}
{{- if $yes }}yes{{ end }}
{{- end }}

{{/* Krateo must leave these objects to Helm, which removes them after the clean-up job, while the operator still runs. */}}
{{- define "vmop.keepUntilCleanup" -}}
krateo.io/teardown: with-release
{{- end }}

{{- define "vmop.cleanupContainer" -}}
securityContext:
  allowPrivilegeEscalation: false
  readOnlyRootFilesystem: true
  capabilities:
    drop:
      - ALL
resources:
  requests:
    cpu: 20m
    memory: 64Mi
  limits:
    memory: 128Mi
{{- end }}
