import clsx from 'clsx'

type BadgeColor = 'gray' | 'blue' | 'green' | 'yellow' | 'red' | 'purple' | 'indigo'

interface BadgeProps {
  children: React.ReactNode
  color?: BadgeColor
  size?: 'sm' | 'md'
}

const colorClasses: Record<BadgeColor, string> = {
  gray: 'bg-gray-100 text-gray-700',
  blue: 'bg-blue-100 text-blue-700',
  green: 'bg-green-100 text-green-700',
  yellow: 'bg-yellow-100 text-yellow-700',
  red: 'bg-red-100 text-red-700',
  purple: 'bg-purple-100 text-purple-700',
  indigo: 'bg-indigo-100 text-indigo-700',
}

export default function Badge({ children, color = 'gray', size = 'md' }: BadgeProps) {
  return (
    <span className={clsx(
      'inline-flex items-center font-medium rounded-full',
      colorClasses[color],
      {
        'px-2 py-0.5 text-xs': size === 'sm',
        'px-2.5 py-1 text-sm': size === 'md',
      }
    )}>
      {children}
    </span>
  )
}

// Status badge helper for leads
export function LeadStatusBadge({ status }: { status: string }) {
  const statusConfig: Record<string, { color: BadgeColor; label: string }> = {
    new: { color: 'blue', label: 'New' },
    attempting_contact: { color: 'yellow', label: 'Attempting' },
    contacted: { color: 'indigo', label: 'Contacted' },
    appointment_set: { color: 'purple', label: 'Appointment' },
    offer_made: { color: 'green', label: 'Offer Made' },
    under_contract: { color: 'green', label: 'Under Contract' },
    closed: { color: 'green', label: 'Closed' },
    dead: { color: 'gray', label: 'Dead' },
    do_not_contact: { color: 'red', label: 'DNC' },
    verified: { color: 'green', label: 'Verified' },
    sent_deals: { color: 'blue', label: 'Sent Deals' },
    interested: { color: 'purple', label: 'Interested' },
    inactive: { color: 'gray', label: 'Inactive' },
  }

  const config = statusConfig[status] || { color: 'gray', label: status }

  return <Badge color={config.color}>{config.label}</Badge>
}

// Status badge for deals
export function DealStatusBadge({ status }: { status: string }) {
  const statusConfig: Record<string, { color: BadgeColor; label: string }> = {
    negotiating: { color: 'yellow', label: 'Negotiating' },
    under_contract: { color: 'blue', label: 'Under Contract' },
    assigned: { color: 'purple', label: 'Assigned' },
    closed: { color: 'green', label: 'Closed' },
    fell_through: { color: 'red', label: 'Fell Through' },
    cancelled: { color: 'gray', label: 'Cancelled' },
  }

  const config = statusConfig[status] || { color: 'gray', label: status }

  return <Badge color={config.color}>{config.label}</Badge>
}
