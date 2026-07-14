{{/*
Expand the name of the chart.
*/}}
{{- define "aiops-platform.name" -}}
{{- default .Chart.Name .Values.platform.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{- define "aiops-platform.fullname" -}}
{{- if .Values.platform.fullnameOverride }}
{{- .Values.platform.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.platform.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{- define "aiops-platform.labels" -}}
helm.sh/chart: {{ include "aiops-platform.chart" . }}
{{ include "aiops-platform.selectorLabels" . }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{- define "aiops-platform.chart" -}}
{{ printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" }}
{{- end }}

{{- define "aiops-platform.selectorLabels" -}}
app.kubernetes.io/name: {{ include "aiops-platform.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{- define "aiops-platform.image" -}}
{{- $registry := .Values.global.imageRegistry -}}
{{- if $registry -}}
{{- printf "%s/%s:%s" $registry .repository .tag -}}
{{- else -}}
{{- printf "%s:%s" .repository .tag -}}
{{- end -}}
{{- end }}
