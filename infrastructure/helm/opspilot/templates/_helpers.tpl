{{- define "opspilot.labels" -}}
app.kubernetes.io/name: {{ .name }}
app.kubernetes.io/instance: {{ .root.Release.Name }}
{{- end }}

{{- define "opspilot.meta" -}}
name: {{ .root.Release.Name }}-{{ .name }}
labels:
  {{- include "opspilot.labels" . | nindent 2 }}
  app.kubernetes.io/part-of: opspilot
  app.kubernetes.io/managed-by: {{ .root.Release.Service }}
{{- end }}

{{- define "opspilot.image" -}}
{{- $tag := required "image.tag is required, e.g. --set image.tag=<commit sha>" .root.Values.image.tag -}}
{{- with .root.Values.image.registry }}{{ . }}/{{ end }}opspilot-{{ .name }}:{{ $tag }}
{{- end }}

{{- define "opspilot.secretName" -}}
{{ .Values.existingSecret | default (printf "%s-secrets" .Release.Name) }}
{{- end }}

{{- define "opspilot.podSecurity" -}}
automountServiceAccountToken: false
securityContext:
  runAsNonRoot: true
  runAsUser: {{ . }}
  runAsGroup: {{ . }}
  fsGroup: {{ . }}
  seccompProfile: { type: RuntimeDefault }
{{- end }}

{{- define "opspilot.containerSecurity" -}}
securityContext:
  allowPrivilegeEscalation: false
  readOnlyRootFilesystem: true
  capabilities: { drop: [ALL] }
{{- end }}
