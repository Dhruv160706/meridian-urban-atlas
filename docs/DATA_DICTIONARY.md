# Data Dictionary

Generated from the populated SQLite schema and observed source structures.

## Observed source structures

- Repo A master catalog: 1,407 CSV/JSON rows; actual CSV columns: id, name, provider_custodian, category, sub_category, description, spatial_resolution, temporal_resolution_and_coverage, spatial_coverage, data_type, format, access_method, access_url, gee_catalog_id, licence_and_cost, access_conditions, typical_planning_uses, known_limitations_accuracy_caveats, india_relevance, last_verified_date, confidence, source_metadata_url.
- Repo A link validation: 2526 CSV rows.
- Repo B institute JSON: 14 profiles, 75 candidates, 49 profile course strings; course crosswalk: 20 rows.

Direct source values are retained in original fields with Verified from source provenance. Missing values remain SQL NULL. Rule-derived fields are kept in enrichment tables with method, confidence, and evidence.

## files (Raw)

| Column | SQLite type |
|---|---|
| file_id | TEXT |
| repository_assignment | TEXT |
| relative_path | TEXT |
| filename | TEXT |
| extension | TEXT |
| mime_type | TEXT |
| size_bytes | INTEGER |
| last_modified_iso | TEXT |
| encoding | TEXT |
| parse_status | TEXT |
| parse_notes_json | TEXT |
| parent_archive | TEXT |

## raw_records (Raw)

| Column | SQLite type |
|---|---|
| raw_id | TEXT |
| file_id | TEXT |
| relative_path | TEXT |
| sheet_or_section | TEXT |
| row_or_page_ref | TEXT |
| cell_coordinates_json | TEXT |
| raw_payload_json | TEXT |
| extracted_hyperlinks_json | TEXT |
| ingested_at_iso | TEXT |

## source_link_checks (Raw)

| Column | SQLite type |
|---|---|
| check_id | TEXT |
| checked_at | TEXT |
| url | TEXT |
| status | TEXT |
| verdict | TEXT |
| final_url | TEXT |
| content_type | TEXT |
| record_count | TEXT |
| record_ids | TEXT |
| detail | TEXT |
| raw_id | TEXT |

## file_reconciliation (Raw)

| Column | SQLite type |
|---|---|
| file_id | TEXT |
| relative_path | TEXT |
| repository_assignment | TEXT |
| source_count | INTEGER |
| loaded_count | INTEGER |
| merged_duplicate_count | INTEGER |
| excluded_count | INTEGER |
| unexplained_delta | INTEGER |
| exclusions_json | TEXT |

## organisations (Normalised)

| Column | SQLite type |
|---|---|
| organisation_id | TEXT |
| name_original | TEXT |
| name_normalised | TEXT |
| org_type_original | TEXT |
| country_original | TEXT |
| website_url | TEXT |

## datasets (Normalised)

| Column | SQLite type |
|---|---|
| dataset_id | TEXT |
| title_original | TEXT |
| title_normalised | TEXT |
| description_original | TEXT |
| category_original | TEXT |
| subcategory_original | TEXT |
| organisation_id | TEXT |
| organisation_name_original | TEXT |
| geography_original | TEXT |
| spatial_resolution_original | TEXT |
| temporal_coverage_original | TEXT |
| format_original | TEXT |
| accessibility_original | TEXT |
| licence_original | TEXT |
| update_frequency_original | TEXT |
| additional_verified_attributes_json | TEXT |
| completeness_score | REAL |
| verified_field_count | INTEGER |
| inferred_field_count | INTEGER |
| is_soft_deleted | INTEGER |
| created_at_iso | TEXT |
| updated_at_iso | TEXT |
| origin | TEXT |

## universities (Normalised)

| Column | SQLite type |
|---|---|
| university_id | TEXT |
| name_original | TEXT |
| name_normalised | TEXT |
| country_original | TEXT |
| city_or_region_original | TEXT |
| institutional_type_original | TEXT |
| website_url_original | TEXT |
| ranking_or_notes_original | TEXT |
| additional_verified_attributes_json | TEXT |
| completeness_score | REAL |
| verified_field_count | INTEGER |
| inferred_field_count | INTEGER |
| is_soft_deleted | INTEGER |
| source_status_original | TEXT |
| origin | TEXT |

## programmes (Normalised)

| Column | SQLite type |
|---|---|
| programme_id | TEXT |
| university_id | TEXT |
| programme_name_original | TEXT |
| programme_name_normalised | TEXT |
| degree_level_original | TEXT |
| specialisation_original | TEXT |
| duration_original | TEXT |
| accreditation_original | TEXT |
| programme_url_original | TEXT |
| syllabus_url_original | TEXT |
| semester_data_available | INTEGER |
| additional_verified_attributes_json | TEXT |
| is_soft_deleted | INTEGER |

## semesters (Normalised)

| Column | SQLite type |
|---|---|
| semester_id | TEXT |
| programme_id | TEXT |
| semester_label_original | TEXT |
| semester_sequence_num | INTEGER |

## courses (Normalised)

| Column | SQLite type |
|---|---|
| course_id | TEXT |
| programme_id | TEXT |
| semester_id | TEXT |
| university_id | TEXT |
| course_code_original | TEXT |
| course_title_original | TEXT |
| course_title_normalised | TEXT |
| course_type_original | TEXT |
| credits_original | TEXT |
| contact_hours_original | TEXT |
| syllabus_description_original | TEXT |
| instructors_original | TEXT |
| additional_verified_attributes_json | TEXT |
| is_soft_deleted | INTEGER |

## resource_links (Normalised)

| Column | SQLite type |
|---|---|
| link_id | TEXT |
| parent_entity_type | TEXT |
| parent_entity_id | TEXT |
| url_original | TEXT |
| url_normalised | TEXT |
| anchor_text_original | TEXT |
| link_source_method | TEXT |
| http_status_code | TEXT |
| link_health_status | TEXT |
| final_redirect_url | TEXT |
| last_checked_at_iso | TEXT |

## field_provenance (Normalised)

| Column | SQLite type |
|---|---|
| provenance_id | TEXT |
| entity_type | TEXT |
| entity_id | TEXT |
| field_name | TEXT |
| raw_id | TEXT |
| file_id | TEXT |
| relative_path | TEXT |
| sheet_or_section | TEXT |
| row_or_page_ref | TEXT |
| provenance_status | TEXT |
| ingested_at_iso | TEXT |

## edit_history_log (Normalised)

| Column | SQLite type |
|---|---|
| edit_id | TEXT |
| entity_type | TEXT |
| entity_id | TEXT |
| field_name | TEXT |
| old_value | TEXT |
| new_value | TEXT |
| edited_at_iso | TEXT |
| provenance_status | TEXT |
| source_note | TEXT |

## enrichment_dataset_attributes (Enrichment)

| Column | SQLite type |
|---|---|
| dataset_id | TEXT |
| planning_discipline | TEXT |
| data_type | TEXT |
| geography_normalised | TEXT |
| country_iso | TEXT |
| spatial_scale_bucket | TEXT |
| spatial_resolution_bucket | TEXT |
| temporal_coverage_bucket | TEXT |
| format_normalised | TEXT |
| accessibility_normalised | TEXT |
| provenance_status | TEXT |
| inference_method | TEXT |
| confidence_score | REAL |
| evidence_terms_json | TEXT |

## enrichment_link_classifications (Enrichment)

| Column | SQLite type |
|---|---|
| link_id | TEXT |
| classification | TEXT |
| provenance_status | TEXT |
| inference_method | TEXT |
| confidence_score | REAL |
| evidence_terms_json | TEXT |

## enrichment_course_domains (Enrichment)

| Column | SQLite type |
|---|---|
| course_id | TEXT |
| domain_name | TEXT |
| provenance_status | TEXT |
| inference_method | TEXT |
| confidence_score | REAL |
| matched_keywords_json | TEXT |
| manual_override_domain | TEXT |
| override_by_user | INTEGER |

## enrichment_course_overlaps (Enrichment)

| Column | SQLite type |
|---|---|
| course_id_a | TEXT |
| course_id_b | TEXT |
| overlap_tier | TEXT |
| similarity_score | REAL |
| shared_domain | TEXT |
| user_review_status | TEXT |

## enrichment_dataset_analysis_matches (Enrichment)

| Column | SQLite type |
|---|---|
| dataset_id | TEXT |
| workflow_name | TEXT |
| confidence_score | REAL |
| matching_rationale | TEXT |
| matched_themes_json | TEXT |
| provenance_status | TEXT |
| inference_method | TEXT |

## enrichment_cross_repo_links (Enrichment)

| Column | SQLite type |
|---|---|
| dataset_id | TEXT |
| course_id | TEXT |
| programme_id | TEXT |
| topic_id | TEXT |
| matching_terms_json | TEXT |
| confidence_score | REAL |
| provenance_status | TEXT |
| inference_method | TEXT |

## conflicts_register (Enrichment)

| Column | SQLite type |
|---|---|
| conflict_id | TEXT |
| entity_type | TEXT |
| primary_entity_id | TEXT |
| conflicting_entity_or_raw_id | TEXT |
| conflicting_fields_json | TEXT |
| resolution_status | TEXT |
| detected_at_iso | TEXT |

## search_index (Enrichment)

| Column | SQLite type |
|---|---|
| entity_type | TEXT |
| entity_id | TEXT |
| search_text | TEXT |

## search_tokens (Enrichment)

| Column | SQLite type |
|---|---|
| token | TEXT |
| entity_type | TEXT |
| entity_id | TEXT |
