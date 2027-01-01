{{/*
The machine's name, in Kubernetes, in vCenter and as its host name. All namespaces share one folder in vCenter, so the name ends
with a mark of the namespace: two orders with the same name never look the same there.
*/}}
{{- define "vm.name" -}}
{{- printf "%s-%s" (.Release.Name | trunc 48 | trimSuffix "-") (sha256sum (printf "%s/%s" .Release.Namespace .Release.Name) | trunc 6) }}
{{- end }}

{{- define "vm.labels" -}}
app.kubernetes.io/name: {{ .Chart.Name }}
app.kubernetes.io/instance: {{ .Release.Name | trunc 63 | trimSuffix "-" }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
helm.sh/chart: {{ printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
krateo.io/composition-id: {{ (.Values.global | default dict).compositionId | default "" | quote }}
{{- end }}
