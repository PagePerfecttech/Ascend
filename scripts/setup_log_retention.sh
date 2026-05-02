#!/bin/bash

# Setup Elasticsearch log retention policies
# This script creates index lifecycle policies for log retention

ELASTICSEARCH_HOST=${ELASTICSEARCH_HOST:-localhost}
ELASTICSEARCH_PORT=${ELASTICSEARCH_PORT:-9200}
ELASTICSEARCH_URL="http://${ELASTICSEARCH_HOST}:${ELASTICSEARCH_PORT}"

echo "Setting up Elasticsearch log retention policies..."

# Create ILM policy for logs
curl -X PUT "${ELASTICSEARCH_URL}/_ilm/policy/logs-policy" \
  -H "Content-Type: application/json" \
  -d '{
    "policy": "logs-policy",
    "phases": {
      "hot": {
        "min_age": "0d",
        "actions": {
          "rollover": {
            "max_primary_shard_size": "50GB",
            "max_age": "1d"
          },
          "set_priority": {
            "priority": 100
          }
        }
      },
      "warm": {
        "min_age": "7d",
        "actions": {
          "set_priority": {
            "priority": 50
          },
          "forcemerge": {
            "max_num_segments": 1
          }
        }
      },
      "cold": {
        "min_age": "30d",
        "actions": {
          "set_priority": {
            "priority": 0
          },
          "searchable_snapshot": {
            "snapshot_repository": "found-snapshots"
          }
        }
      },
      "delete": {
        "min_age": "90d",
        "actions": {
          "delete": {}
        }
      }
    }
  }'

echo "ILM policy created successfully"

# Create index template with ILM policy
curl -X PUT "${ELASTICSEARCH_URL}/_index_template/logs-template" \
  -H "Content-Type: application/json" \
  -d '{
    "index_patterns": ["logs-*"],
    "template": {
      "settings": {
        "number_of_shards": 1,
        "number_of_replicas": 0,
        "index.lifecycle.name": "logs-policy",
        "index.lifecycle.rollover_alias": "logs"
      },
      "mappings": {
        "properties": {
          "timestamp": {
            "type": "date"
          },
          "level": {
            "type": "keyword"
          },
          "logger": {
            "type": "keyword"
          },
          "message": {
            "type": "text"
          },
          "request_id": {
            "type": "keyword"
          },
          "user_id": {
            "type": "keyword"
          },
          "goal_id": {
            "type": "keyword"
          },
          "environment": {
            "type": "keyword"
          },
          "app_version": {
            "type": "keyword"
          }
        }
      }
    }
  }'

echo "Index template created successfully"

# Create initial index
curl -X PUT "${ELASTICSEARCH_URL}/logs-000001" \
  -H "Content-Type: application/json" \
  -d '{
    "aliases": {
      "logs": {
        "is_write_index": true
      }
    }
  }'

echo "Initial index created successfully"

# Verify setup
echo ""
echo "Verifying setup..."
echo ""
echo "ILM Policies:"
curl -s "${ELASTICSEARCH_URL}/_ilm/policy" | jq .

echo ""
echo "Index Templates:"
curl -s "${ELASTICSEARCH_URL}/_index_template" | jq .

echo ""
echo "Indices:"
curl -s "${ELASTICSEARCH_URL}/_cat/indices?v"

echo ""
echo "Log retention setup completed!"
