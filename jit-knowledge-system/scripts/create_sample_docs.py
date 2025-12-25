#!/usr/bin/env python3
"""
create_sample_docs.py - Generate sample policy PDFs for testing

This script creates realistic policy documents that can be used to test
the JIT Knowledge System's retrieval capabilities.
"""

import os
import sys
from pathlib import Path
from datetime import date

# Output directory
SCRIPT_DIR = Path(__file__).parent
PROJECT_DIR = SCRIPT_DIR.parent
SAMPLE_DOCS_DIR = PROJECT_DIR / "backend" / "sample_docs"
SAMPLE_DOCS_DIR.mkdir(exist_ok=True)


def create_styles():
    """Create custom paragraph styles."""
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_JUSTIFY
    
    styles = getSampleStyleSheet()
    
    styles.add(ParagraphStyle(
        name='Section',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=12,
    ))
    
    styles.add(ParagraphStyle(
        name='Subsection',
        parent=styles['Heading3'],
        fontSize=12,
        spaceAfter=8,
    ))
    
    styles.add(ParagraphStyle(
        name='Body',
        parent=styles['Normal'],
        fontSize=10,
        alignment=TA_JUSTIFY,
        spaceAfter=8,
        leading=14,
    ))
    
    return styles


def create_florida_flood_policy():
    """Create Florida Flood Insurance Policy document."""
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    
    output_path = SAMPLE_DOCS_DIR / "florida_flood_policy_2024.pdf"
    doc = SimpleDocTemplate(str(output_path), pagesize=letter)
    styles = create_styles()
    story = []
    
    # Title
    story.append(Paragraph("Florida Flood Insurance Policy Guidelines", styles['Title']))
    story.append(Paragraph("Effective Date: January 1, 2024 | Version 2.0", styles['Normal']))
    story.append(Spacer(1, 0.5*inch))
    
    # Section 1
    story.append(Paragraph("1. General Provisions", styles['Section']))
    story.append(Paragraph("1.1 Scope and Applicability", styles['Subsection']))
    story.append(Paragraph(
        """This policy applies to all flood insurance claims filed in the State of Florida 
        for residential and commercial properties. All adjusters and claims processors must 
        follow these guidelines when evaluating flood damage claims. The National Flood 
        Insurance Program (NFIP) regulations serve as the baseline for all coverage 
        determinations.""",
        styles['Body']
    ))
    
    # Section 2
    story.append(Paragraph("2. Coverage Determination", styles['Section']))
    story.append(Paragraph("2.1 Eligible Properties", styles['Subsection']))
    story.append(Paragraph(
        """Properties located in Special Flood Hazard Areas (SFHA) designated as Zones A, 
        AE, AH, AO, AR, V, or VE are eligible for coverage. Properties in Zone X (areas of 
        minimal flood hazard) may also obtain coverage but are not required to maintain 
        flood insurance.""",
        styles['Body']
    ))
    
    story.append(Paragraph("2.2 Coverage Limits", styles['Subsection']))
    story.append(Paragraph(
        """Maximum coverage limits for residential properties are $250,000 for building 
        coverage and $100,000 for contents coverage. Commercial properties may obtain up 
        to $500,000 for building coverage and $500,000 for contents coverage under the 
        NFIP standard policy.""",
        styles['Body']
    ))
    
    # Section 3 - Basement Coverage
    story.append(Paragraph("3. Basement Coverage Provisions", styles['Section']))
    story.append(Paragraph("3.1 Definition of Basement", styles['Subsection']))
    story.append(Paragraph(
        """A basement is defined as any area of the building having its floor subgrade 
        (below ground level) on all sides. This includes sunken living rooms, sunken 
        family rooms, or any other portion of a building where the floor is below ground 
        level on all sides.""",
        styles['Body']
    ))
    
    story.append(Paragraph("3.2 Basement Coverage Exclusions", styles['Subsection']))
    story.append(Paragraph(
        """IMPORTANT: For residential properties in flood zones A, AE, AH, AO, AR, V, 
        and VE, basement coverage is LIMITED to the following items only: Central 
        air conditioners, cisterns, drywall for walls and ceilings to a height of 12 
        inches above the basement floor, electrical junction and circuit breaker boxes, 
        electrical outlets and switches, elevators and related equipment, fuel tanks, 
        furnaces, hot water heaters, heat pumps, stairways attached to the building, 
        washer and dryer hookups, and well water tanks and pumps. Finished basement 
        areas, including flooring, paneling, furniture, and personal belongings stored 
        in basements are NOT covered under the standard flood insurance policy.""",
        styles['Body']
    ))
    
    # Section 4 - Flood Zones
    story.append(PageBreak())
    story.append(Paragraph("4. Flood Zone Requirements", styles['Section']))
    story.append(Paragraph("4.1 High-Risk Zones", styles['Subsection']))
    story.append(Paragraph(
        """Properties in A and V zones face the highest flood risk. Zone A areas are 
        subject to inundation by the 1-percent-annual-chance flood event. Zone V areas 
        are coastal areas subject to additional hazards from storm-induced velocity 
        wave action. Mandatory purchase requirements apply to all properties with 
        federally-backed mortgages in these zones.""",
        styles['Body']
    ))
    
    story.append(Paragraph("4.2 Zone AE Specific Requirements", styles['Subsection']))
    story.append(Paragraph(
        """Zone AE is the most common high-risk flood zone in Florida. These areas have 
        been studied in detail and Base Flood Elevations (BFEs) have been determined. 
        For Zone AE claims, adjusters must verify: The property's elevation relative 
        to the BFE, whether the building was constructed in compliance with local 
        floodplain management ordinances, the presence of proper flood vents in 
        enclosures below the BFE, and documentation of any permitted improvements 
        that may affect flood risk.""",
        styles['Body']
    ))
    
    # Section 5 - Claims Process
    story.append(Paragraph("5. Claims Processing Procedures", styles['Section']))
    story.append(Paragraph("5.1 Initial Claim Filing", styles['Subsection']))
    story.append(Paragraph(
        """Policyholders must report flood damage claims within 60 days of the flood event. 
        Initial claims should include: Completed Proof of Loss form, photographs of all 
        damage, inventory of damaged items with estimated values, copy of the insurance 
        policy declarations page, and any repair estimates obtained.""",
        styles['Body']
    ))
    
    story.append(Paragraph("5.2 Payment Authorization", styles['Subsection']))
    story.append(Paragraph(
        """Payment authorization levels: Claims under $10,000 may be authorized by 
        the assigned adjuster. Claims between $10,000 and $50,000 require review 
        by a senior claims examiner. Claims between $50,000 and $150,000 require 
        approval by the claims manager. Claims exceeding $150,000 require review by 
        the special investigations unit and approval by the regional claims director.""",
        styles['Body']
    ))
    
    doc.build(story)
    print(f"Created: {output_path}")
    return output_path


def create_california_fire_policy():
    """Create California Fire Insurance Guidelines document."""
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    
    output_path = SAMPLE_DOCS_DIR / "california_fire_guidelines_2024.pdf"
    doc = SimpleDocTemplate(str(output_path), pagesize=letter)
    styles = create_styles()
    story = []
    
    # Title
    story.append(Paragraph("California Wildfire Insurance Guidelines", styles['Title']))
    story.append(Paragraph("Effective Date: March 1, 2024 | Version 1.5", styles['Normal']))
    story.append(Spacer(1, 0.5*inch))
    
    # Section 1
    story.append(Paragraph("1. Introduction and Scope", styles['Section']))
    story.append(Paragraph(
        """These guidelines apply to all fire and wildfire insurance claims for properties 
        located in the State of California. Given the increasing frequency and severity 
        of wildfires in California, these guidelines establish specific procedures for 
        claims processing, coverage determination, and risk assessment.""",
        styles['Body']
    ))
    
    # Section 2 - Risk Zones
    story.append(Paragraph("2. Fire Hazard Severity Zones", styles['Section']))
    story.append(Paragraph("2.1 Zone Classifications", styles['Subsection']))
    story.append(Paragraph(
        """California properties are classified into Fire Hazard Severity Zones (FHSZ): 
        Very High Fire Hazard Severity Zone (VHFHSZ) - Areas with the greatest potential 
        for fire damage based on vegetation, topography, weather, and ember exposure. 
        High Fire Hazard Severity Zone - Areas with significant but somewhat lower fire 
        risk. Moderate Fire Hazard Severity Zone - Areas with moderate fire risk and 
        wildland-urban interface concerns.""",
        styles['Body']
    ))
    
    # Section 3 - Defensible Space
    story.append(Paragraph("3. Defensible Space Requirements", styles['Section']))
    story.append(Paragraph("3.1 Zone 0 (Ember-Resistant Zone)", styles['Subsection']))
    story.append(Paragraph(
        """Zone 0 extends 0-5 feet from buildings. This zone requires: No combustible 
        items including plants, mulch, and debris. Hardscaping with gravel, stone, or 
        concrete is recommended. No storage of firewood or combustible materials. 
        Regular removal of leaves and debris from gutters and roofs.""",
        styles['Body']
    ))
    
    story.append(Paragraph("3.2 Zone 1 (Lean, Clean, and Green)", styles['Subsection']))
    story.append(Paragraph(
        """Zone 1 extends 5-30 feet from buildings and requires: Removal of all dead 
        plants and vegetation. Spacing of trees to prevent canopy fire spread with a 
        minimum of 10 feet between crowns. Trimming of tree branches to at least 6 
        feet from ground. Use of fire-resistant plants and groundcover.""",
        styles['Body']
    ))
    
    # Section 4 - Claims Processing
    story.append(PageBreak())
    story.append(Paragraph("4. Fire Claims Processing", styles['Section']))
    story.append(Paragraph("4.1 Initial Assessment", styles['Subsection']))
    story.append(Paragraph(
        """Fire claims require immediate attention. Within 24 hours of claim filing, 
        an adjuster must be assigned. For declared catastrophe events, mobile claims 
        units will be deployed to affected areas. Initial assessment must document: 
        Cause and origin of fire if determinable, extent of structural damage, 
        contents damage inventory, additional living expense needs, and any immediate 
        safety hazards requiring mitigation.""",
        styles['Body']
    ))
    
    story.append(Paragraph("4.2 Total Loss Determination", styles['Subsection']))
    story.append(Paragraph(
        """A property is considered a total loss when the cost of repair exceeds 75% 
        of the replacement cost value, or when the property is unsafe for habitation 
        and cannot be reasonably restored. Total loss claims require: Independent 
        structural engineering assessment, complete inventory of all contents, 
        documentation of landscaping and outbuilding damage, and calculation of 
        code upgrade costs for rebuilding.""",
        styles['Body']
    ))
    
    # Section 5 - Coverage
    story.append(Paragraph("5. Coverage Provisions", styles['Section']))
    story.append(Paragraph("5.1 Additional Living Expenses", styles['Subsection']))
    story.append(Paragraph(
        """When a covered fire loss renders the home uninhabitable, Additional Living 
        Expense (ALE) coverage provides: Reasonable temporary housing costs, increased 
        food costs beyond normal expenses, laundry and storage costs, pet boarding if 
        necessary, and moving and storage expenses. ALE is typically limited to 24 
        months or until the home is repaired or rebuilt, whichever is shorter.""",
        styles['Body']
    ))
    
    doc.build(story)
    print(f"Created: {output_path}")
    return output_path


def create_general_claims_sop():
    """Create General Claims SOP document."""
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    
    output_path = SAMPLE_DOCS_DIR / "general_claims_sop_2024.pdf"
    doc = SimpleDocTemplate(str(output_path), pagesize=letter)
    styles = create_styles()
    story = []
    
    # Title
    story.append(Paragraph("Standard Operating Procedures: Claims Processing", styles['Title']))
    story.append(Paragraph("Effective Date: January 1, 2024 | Version 3.0 | All Jurisdictions", styles['Normal']))
    story.append(Spacer(1, 0.5*inch))
    
    # Section 1
    story.append(Paragraph("1. Purpose and Scope", styles['Section']))
    story.append(Paragraph(
        """This Standard Operating Procedure (SOP) establishes the procedures for 
        processing all insurance claims across all lines of business. These procedures 
        apply to all claims handlers, adjusters, and supervisory personnel. Compliance 
        with this SOP is mandatory and subject to audit.""",
        styles['Body']
    ))
    
    # Section 2 - Intake
    story.append(Paragraph("2. Claims Intake Procedures", styles['Section']))
    story.append(Paragraph("2.1 Initial Contact", styles['Subsection']))
    story.append(Paragraph(
        """All claims must be initiated through one of the following channels: 
        Customer Service Center available 24/7, online claims portal, mobile 
        application, or agent/broker submission. Regardless of intake method, 
        all claims must be entered into the claims management system within 
        2 hours of receipt.""",
        styles['Body']
    ))
    
    # Section 3 - Investigation
    story.append(Paragraph("3. Investigation Procedures", styles['Section']))
    story.append(Paragraph("3.1 Documentation Requirements", styles['Subsection']))
    story.append(Paragraph(
        """All claims must be thoroughly documented. Required documentation includes: 
        Completed First Notice of Loss form, photographs of damage (minimum 20 photos 
        for property claims), witness statements if available, police or fire department 
        reports, medical records for injury claims, repair estimates from licensed 
        contractors, inventory of damaged items with values, and proof of ownership 
        or purchase receipts when available.""",
        styles['Body']
    ))
    
    # Section 4 - Adjudication
    story.append(PageBreak())
    story.append(Paragraph("4. Adjudication Standards", styles['Section']))
    story.append(Paragraph("4.1 Coverage Analysis", styles['Subsection']))
    story.append(Paragraph(
        """Coverage determination must follow this sequence: Verify policy was in force 
        at time of loss, confirm the type of loss is covered under the policy, review 
        all applicable exclusions, check for any endorsements that modify coverage, 
        apply any applicable deductibles, and calculate coverage limits and sublimits. 
        All coverage decisions must cite specific policy language.""",
        styles['Body']
    ))
    
    story.append(Paragraph("4.2 Settlement Authority", styles['Subsection']))
    story.append(Paragraph(
        """Settlement authority levels are as follows: Level 1 Adjuster up to $25,000, 
        Level 2 Adjuster up to $75,000, Senior Examiner up to $150,000, Claims Manager 
        up to $500,000, Claims Director up to $1,000,000, Executive Committee over 
        $1,000,000. All settlements must be documented with detailed rationale for 
        the payment amount.""",
        styles['Body']
    ))
    
    # Section 5 - Payment
    story.append(Paragraph("5. Payment Procedures", styles['Section']))
    story.append(Paragraph("5.1 Payment Timing", styles['Subsection']))
    story.append(Paragraph(
        """State regulations govern payment timing. General standards: Undisputed claims 
        must be paid within 30 days of proof of loss receipt. Partial payments for 
        undisputed portions should be made promptly. Denied claims must receive written 
        explanation within 15 days of decision. Supplement payments must be issued 
        within 30 days of approval.""",
        styles['Body']
    ))
    
    doc.build(story)
    print(f"Created: {output_path}")
    return output_path


def main():
    """Create all sample documents."""
    print("Creating sample policy documents...")
    print("-" * 50)
    
    try:
        from reportlab.lib.pagesizes import letter
    except ImportError:
        print("Installing reportlab...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "reportlab", "--break-system-packages"])
        from reportlab.lib.pagesizes import letter
    
    create_florida_flood_policy()
    create_california_fire_policy()
    create_general_claims_sop()
    
    print("-" * 50)
    print(f"Sample documents created in: {SAMPLE_DOCS_DIR}")


if __name__ == "__main__":
    main()
