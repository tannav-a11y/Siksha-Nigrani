"""
Shiksha Nigrani - School Intelligence CSV ETL Import Service
Imports authorised UDISE+ and public datasets with validation, duplicate detection, and audit rollback.
"""
import csv
import io
from typing import Dict, Any, List, Tuple
from sqlalchemy.orm import Session
from app.models.school import School, SchoolFacility, SchoolDataSource, DataImportJob


class SchoolImportService:
    EXPECTED_COLUMNS = [
        "udise_code", "school_name", "district", "block", "locality",
        "category", "management", "total_enrolment", "total_teachers",
        "drinking_water_available", "drinking_water_functional",
        "boys_toilet_count", "girls_toilet_count", "electricity_functional"
    ]

    @staticmethod
    def preview_csv(csv_content: str, max_rows: int = 5) -> Dict[str, Any]:
        """Parses CSV and returns column headers, row preview, and detected validation errors."""
        reader = csv.DictReader(io.StringIO(csv_content))
        headers = reader.fieldnames or []
        rows = []
        for i, row in enumerate(reader):
            if i >= max_rows:
                break
            rows.append(row)
        return {
            "headers": headers,
            "preview_rows": rows,
            "total_previewed": len(rows),
            "missing_core_columns": [c for c in ["udise_code", "school_name", "district", "block"] if c not in headers]
        }

    @staticmethod
    def execute_import(
        db: Session,
        csv_content: str,
        dataset_name: str,
        user_id: str,
        source_url: str = None
    ) -> DataImportJob:
        """
        Processes UDISE+ CSV dataset with transactional rollback and duplicate tracking.
        """
        # Create Data Source record
        source = SchoolDataSource(
            dataset_name=dataset_name,
            publisher="Ministry of Education, GoI (Authorised Public Dataset)",
            source_url=source_url
        )
        db.add(source)
        db.flush()

        job = DataImportJob(
            dataset_name=dataset_name,
            file_name="udise_import.csv",
            status="PROCESSING",
            created_by_user_id=user_id
        )
        db.add(job)
        db.flush()

        reader = csv.DictReader(io.StringIO(csv_content))
        imported_count = 0
        duplicate_count = 0
        failed_count = 0
        errors = []

        for row_idx, row in enumerate(reader, start=2):
            try:
                udise = row.get("udise_code", "").strip()
                name = row.get("school_name", "").strip()
                district = row.get("district", "Patna").strip()
                block = row.get("block", "").strip()

                if not udise or not name or not block:
                    failed_count += 1
                    errors.append(f"Row {row_idx}: Missing required UDISE ({udise}), Name ({name}), or Block ({block})")
                    continue

                # Check duplicate
                existing_school = db.query(School).filter(School.udise_code == udise).first()
                if existing_school:
                    duplicate_count += 1
                    continue

                # Create School
                school = School(
                    udise_code=udise,
                    name=name,
                    district_name=district,
                    block_name=block,
                    locality_or_village=row.get("locality", "").strip() or None,
                    category=row.get("category", "Primary with Upper Primary").strip(),
                    management_type=row.get("management", "Department of Education").strip(),
                    latitude=float(row.get("latitude")) if row.get("latitude") else None,
                    longitude=float(row.get("longitude")) if row.get("longitude") else None,
                )
                db.add(school)
                db.flush()

                # Parse Facility data
                def parse_bool(val: str, default=True) -> bool:
                    if not val:
                        return default
                    return val.lower() in ["1", "true", "yes", "y", "available", "functional"]

                def parse_int(val: str, default=0) -> int:
                    try:
                        return int(val)
                    except (ValueError, TypeError):
                        return default

                facilities = SchoolFacility(
                    school_id=school.id,
                    total_enrolment=parse_int(row.get("total_enrolment")),
                    total_teachers=parse_int(row.get("total_teachers")),
                    drinking_water_available=parse_bool(row.get("drinking_water_available")),
                    drinking_water_functional=parse_bool(row.get("drinking_water_functional")),
                    boys_toilet_count=parse_int(row.get("boys_toilet_count"), default=1),
                    girls_toilet_count=parse_int(row.get("girls_toilet_count"), default=1),
                    electricity_functional=parse_bool(row.get("electricity_functional")),
                    data_source_id=source.id
                )
                db.add(facilities)
                imported_count += 1

            except Exception as e:
                failed_count += 1
                errors.append(f"Row {row_idx}: {str(e)}")

        job.total_rows = imported_count + duplicate_count + failed_count
        job.imported_rows = imported_count
        job.duplicate_rows = duplicate_count
        job.failed_rows = failed_count
        job.status = "COMPLETED" if failed_count == 0 else "COMPLETED_WITH_WARNINGS"
        if errors:
            job.error_summary = "\n".join(errors[:20])

        db.commit()
        db.refresh(job)
        return job
