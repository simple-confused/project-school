import React from 'react';

interface Props {
  staff: {
    name: string;
    designation?: string;
    id?: string | number;
    profile_picture_url?: string | null;
    joining_date?: string | null;
  };
  school: {
    name: string;
    logo_url?: string | null;
    email?: string | null;
    mobile?: string | null;
    address?: string | null;
  };
}

export const StaffIDStyle1: React.FC<Props> = ({ staff, school }) => (
  <div style={{ width: '1012px', height: '638px', overflow: 'hidden', backgroundColor: '#fff', fontFamily: 'Arial, sans-serif', position: 'relative', border: '1px solid #ddd' }}>
    {/* Header with school info and logo */}
    <div style={{ backgroundColor: '#fff', padding: '16px 24px', display: 'flex', alignItems: 'center', gap: '16px' }}>
      {school.logo_url && (
        <img 
          src={school.logo_url} 
          alt="School Logo" 
          crossOrigin="anonymous"
          style={{ width: '60px', height: '60px', objectFit: 'contain' }}
        />
      )}
      <div style={{ flex: 1 }}>
        <div style={{ fontSize: '20px', fontWeight: 'bold', color: '#000', lineHeight: '1.3' }}>{school.name}</div>
      </div>
      {/* Staff Card Title on the right */}
      <div style={{ textAlign: 'right' }}>
        <div style={{ fontSize: '48px', fontWeight: 'bold', color: '#8B1538', letterSpacing: '4px' }}>STAFF CARD</div>
      </div>
    </div>

    {/* Main Content Area - Side by side layout */}
    <div style={{ display: 'flex', backgroundColor: '#fff', padding: '0', height: 'calc(100% - 92px)' }}>
      {/* Left side - Photo with border */}
      <div style={{ padding: '24px', backgroundColor: '#fff', display: 'flex', flexDirection: 'column', justifyContent: 'flex-start' }}>
        <div style={{ border: '6px solid #8B1538', padding: '6px', backgroundColor: '#fff' }}>
          {staff.profile_picture_url ? (
            <img 
              src={staff.profile_picture_url} 
              alt="Staff" 
              crossOrigin="anonymous"
              style={{ width: '240px', height: '300px', objectFit: 'cover', display: 'block' }}
            />
          ) : (
            <div style={{ width: '240px', height: '300px', backgroundColor: '#8B1538', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <span style={{ color: '#ffffff', fontSize: '80px', fontWeight: 'bold' }}>
                {(staff.name?.split(' ').map(n => n.charAt(0)).join('').substring(0, 2) || '').toUpperCase()}
              </span>
            </div>
          )}
        </div>
        {/* Barcode placeholder */}
        <div style={{ marginTop: '16px', height: '60px', background: 'repeating-linear-gradient(90deg, #000 0px, #000 3px, #fff 3px, #fff 6px)', width: '252px' }}></div>
      </div>

      {/* Right side - Staff Name and Details */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', backgroundColor: '#fff' }}>
        {/* Staff Name Bar */}
        <div style={{ backgroundColor: '#8B1538', padding: '20px 32px', marginTop: '24px', marginRight: '24px', marginLeft: '0' }}>
          <div style={{ fontSize: '36px', fontWeight: 'bold', color: '#fff' }}>
            {staff.name}
          </div>
        </div>

        {/* Staff Details */}
        <div style={{ flex: 1, padding: '32px', paddingTop: '48px', color: '#000', backgroundColor: '#fff' }}>
          <div style={{ marginBottom: '20px', display: 'flex', alignItems: 'baseline' }}>
            <span style={{ fontSize: '20px', color: '#000', fontWeight: '600', minWidth: '180px' }}>Staff ID</span>
            <span style={{ fontSize: '20px', color: '#000' }}>: {staff.id || 'N/A'}</span>
          </div>

          <div style={{ marginBottom: '20px', display: 'flex', alignItems: 'baseline' }}>
            <span style={{ fontSize: '20px', color: '#000', fontWeight: '600', minWidth: '180px' }}>Designation</span>
            <span style={{ fontSize: '20px', color: '#000' }}>: {staff.designation || 'Staff Member'}</span>
          </div>

          <div style={{ marginBottom: '20px', display: 'flex', alignItems: 'baseline' }}>
            <span style={{ fontSize: '20px', color: '#000', fontWeight: '600', minWidth: '180px' }}>Joining Date</span>
            <span style={{ fontSize: '20px', color: '#000' }}>: {staff.joining_date || 'N/A'}</span>
          </div>

          <div style={{ marginBottom: '20px', display: 'flex', alignItems: 'baseline' }}>
            <span style={{ fontSize: '20px', color: '#000', fontWeight: '600', minWidth: '180px' }}>Contact</span>
            <span style={{ fontSize: '20px', color: '#000' }}>: {school.mobile || 'N/A'}</span>
          </div>

          <div style={{ marginBottom: '20px', display: 'flex', alignItems: 'baseline' }}>
            <span style={{ fontSize: '20px', color: '#000', fontWeight: '600', minWidth: '180px' }}>Valid Until</span>
            <span style={{ fontSize: '20px', color: '#000' }}>: June 2026</span>
          </div>
        </div>
      </div>
    </div>
  </div>
);

export default StaffIDStyle1;