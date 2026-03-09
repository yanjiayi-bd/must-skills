#!/usr/bin/env python3
"""
STATE.yaml 项目管理 - 多Agent协作框架
MVP Implementation
"""

import os
import sys
import yaml
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

class StateManager:
    """Manage STATE.yaml file"""
    
    def __init__(self, state_path: str = "STATE.yaml"):
        self.state_path = state_path
        self.state = self.load()
    
    def load(self) -> Dict[str, Any]:
        """Load and parse STATE.yaml"""
        if os.path.exists(self.state_path):
            with open(self.state_path, 'r') as f:
                return yaml.safe_load(f)
        return self._create_default()
    
    def save(self):
        """Save state to STATE.yaml"""
        self.state['updated'] = datetime.now().isoformat()
        with open(self.state_path, 'w') as f:
            yaml.dump(self.state, f, default_flow_style=False, sort_keys=False)
    
    def _create_default(self) -> Dict[str, Any]:
        """Create default STATE.yaml structure"""
        return {
            'project': 'New Project',
            'version': '1.0',
            'updated': datetime.now().isoformat(),
            'phases': [],
            'agents': {},
            'settings': {
                'auto_assign': True,
                'escalation_hours': 24,
                'notify_on_block': True
            }
        }
    
    def get_project_name(self) -> str:
        return self.state.get('project', 'Untitled')
    
    def get_phases(self) -> List[Dict[str, Any]]:
        return self.state.get('phases', [])
    
    def get_agents(self) -> Dict[str, Dict[str, Any]]:
        return self.state.get('agents', {})
    
    def get_ready_phases(self) -> List[Dict[str, Any]]:
        """Get phases ready to execute (pending + dependencies met)"""
        ready = []
        phases = self.get_phases()
        
        # Build status map
        status_map = {p['id']: p['status'] for p in phases}
        
        for phase in phases:
            if phase['status'] != 'pending':
                continue
            
            # Check dependencies
            deps = phase.get('depends_on', [])
            deps_met = all(status_map.get(d) == 'completed' for d in deps)
            
            if deps_met:
                ready.append(phase)
        
        return ready
    
    def get_blocked_phases(self) -> List[Dict[str, Any]]:
        """Get phases that are blocked"""
        blocked = []
        for phase in self.get_phases():
            if phase.get('blockers'):
                blocked.append(phase)
        return blocked
    
    def get_in_progress_phases(self) -> List[Dict[str, Any]]:
        """Get phases currently in progress"""
        return [p for p in self.get_phases() if p['status'] == 'in_progress']
    
    def update_phase_status(self, phase_id: str, status: str):
        """Update phase status"""
        for phase in self.get_phases():
            if phase['id'] == phase_id:
                old_status = phase['status']
                phase['status'] = status
                
                if status == 'in_progress' and old_status != 'in_progress':
                    phase['started_at'] = datetime.now().isoformat()
                elif status == 'completed':
                    phase['completed_at'] = datetime.now().isoformat()
                    # Clear blockers
                    phase['blockers'] = []
                
                self.save()
                return True
        return False
    
    def get_idle_agents(self) -> List[str]:
        """Get list of idle agent IDs"""
        idle = []
        for agent_id, agent in self.get_agents().items():
            if agent.get('status') == 'idle':
                idle.append(agent_id)
        return idle
    
    def assign_agent(self, phase_id: str, agent_id: str) -> bool:
        """Assign agent to phase"""
        agents = self.get_agents()
        if agent_id not in agents:
            return False
        
        agent = agents[agent_id]
        if agent.get('status') != 'idle':
            return False
        
        # Update phase
        for phase in self.get_phases():
            if phase['id'] == phase_id:
                phase['agent'] = agent_id
                phase['status'] = 'in_progress'
                phase['started_at'] = datetime.now().isoformat()
                
                # Update agent
                agent['status'] = 'working'
                agent['current_task'] = phase_id
                
                self.save()
                return True
        
        return False
    
    def release_agent(self, agent_id: str):
        """Release agent from current task"""
        agents = self.get_agents()
        if agent_id in agents:
            agent = agents[agent_id]
            agent['status'] = 'idle'
            agent['current_task'] = None
            agent.pop('blocked_by', None)
            self.save()

class BlockageManager:
    """Manage and escalate blockages"""
    
    def __init__(self, state_manager: StateManager):
        self.state = state_manager
    
    def detect_blockages(self) -> List[Dict[str, Any]]:
        """Detect all blockages in the project"""
        blockages = []
        
        for phase in self.state.get_blocked_phases():
            for blocker in phase.get('blockers', []):
                blockages.append({
                    'phase': phase['id'],
                    'phase_name': phase['name'],
                    'blocked_by': blocker['blocked_by'],
                    'reason': blocker['reason'],
                    'since': blocker.get('since', 'unknown')
                })
        
        # Check for agent blockages
        for agent_id, agent in self.state.get_agents().items():
            if agent.get('status') == 'blocked':
                blockages.append({
                    'agent': agent_id,
                    'blocked_by': agent.get('blocked_by'),
                    'type': 'agent_blocked'
                })
        
        return blockages
    
    def get_long_blockages(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get blockages exceeding threshold"""
        long_blocks = []
        threshold = datetime.now() - timedelta(hours=hours)
        
        for blockage in self.detect_blockages():
            since = blockage.get('since')
            if since and since != 'unknown':
                try:
                    since_dt = datetime.fromisoformat(since.replace('Z', '+00:00'))
                    if since_dt < threshold:
                        blockage['hours_blocked'] = (datetime.now() - since_dt).total_seconds() / 3600
                        long_blocks.append(blockage)
                except:
                    pass
        
        return long_blocks

class StateCLI:
    """CLI interface for STATE.yaml management"""
    
    def __init__(self, state_path: str = "STATE.yaml"):
        self.state = StateManager(state_path)
        self.blockage = BlockageManager(self.state)
    
    def status(self) -> str:
        """Show project status"""
        lines = [f"📊 **{self.state.get_project_name()}**\n"]
        
        # Summary
        phases = self.state.get_phases()
        status_counts = {'pending': 0, 'in_progress': 0, 'completed': 0, 'blocked': 0}
        for p in phases:
            status = p['status']
            if p.get('blockers'):
                status_counts['blocked'] += 1
            else:
                status_counts[status] = status_counts.get(status, 0) + 1
        
        lines.append(f"**进度**: {status_counts['completed']}/{len(phases)} 完成")
        lines.append(f"**状态**: 🟢{status_counts['pending']} 🟡{status_counts['in_progress']} ✅{status_counts['completed']} 🔴{status_counts['blocked']}\n")
        
        # Phases
        lines.append("**Phases**:")
        for phase in phases:
            status_icon = {
                'pending': '⏸️',
                'in_progress': '🔄',
                'completed': '✅'
            }.get(phase['status'], '❓')
            
            if phase.get('blockers'):
                status_icon = '🔴'
            
            agent = phase.get('agent', 'unassigned')
            lines.append(f"  {status_icon} {phase['name']} ({agent})")
        
        # Agents
        lines.append("\n**Agents**:")
        for agent_id, agent in self.state.get_agents().items():
            status_icon = {
                'idle': '🟢',
                'working': '🔄',
                'blocked': '🔴'
            }.get(agent['status'], '❓')
            
            current = agent.get('current_task', 'idle')
            lines.append(f"  {status_icon} {agent['name']}: {current}")
        
        return "\n".join(lines)
    
    def run(self) -> str:
        """Execute ready phases"""
        ready = self.state.get_ready_phases()
        idle_agents = self.state.get_idle_agents()
        
        if not ready:
            return "⏸️ No phases ready to execute"
        
        if not idle_agents:
            return "⚠️ No idle agents available"
        
        assigned = []
        for phase in ready:
            if not idle_agents:
                break
            
            agent_id = idle_agents.pop(0)
            if self.state.assign_agent(phase['id'], agent_id):
                assigned.append(f"{phase['name']} → {agent_id}")
        
        if assigned:
            return "🚀 Assigned:\n" + "\n".join(f"  - {a}" for a in assigned)
        return "⚠️ Assignment failed"
    
    def blockers(self) -> str:
        """Show blockages"""
        blockages = self.blockage.detect_blockages()
        
        if not blockages:
            return "✅ No blockages detected"
        
        lines = [f"🔴 **Blockages** ({len(blockages)}):\n"]
        
        for b in blockages:
            if 'phase' in b:
                lines.append(f"  - {b['phase_name']} blocked by {b['blocked_by']}")
                lines.append(f"    Reason: {b['reason']}")
            else:
                lines.append(f"  - Agent {b['agent']} blocked by {b['blocked_by']}")
        
        # Check for long blockages
        long_blocks = self.blockage.get_long_blockages(24)
        if long_blocks:
            lines.append(f"\n⚠️ **Long blockages** (>24h): {len(long_blocks)}")
        
        return "\n".join(lines)
    
    def update(self, phase_id: str, status: str) -> str:
        """Update phase status"""
        if self.state.update_phase_status(phase_id, status):
            # Release agent if completed
            if status == 'completed':
                for phase in self.state.get_phases():
                    if phase['id'] == phase_id:
                        agent_id = phase.get('agent')
                        if agent_id:
                            self.state.release_agent(agent_id)
                            return f"✅ {phase_id} → {status} (agent released)"
            return f"✅ {phase_id} → {status}"
        return f"❌ Phase {phase_id} not found"

def main():
    """CLI entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='STATE.yaml Project Manager')
    parser.add_argument('--state', '-s', default='STATE.yaml', help='Path to STATE.yaml')
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # status
    subparsers.add_parser('status', help='Show project status')
    
    # run
    subparsers.add_parser('run', help='Execute ready phases')
    
    # blockers
    subparsers.add_parser('blockers', help='Show blockages')
    
    # update
    update_parser = subparsers.add_parser('update', help='Update phase status')
    update_parser.add_argument('phase_id', help='Phase ID')
    update_parser.add_argument('status', choices=['pending', 'in_progress', 'completed', 'blocked'])
    
    args = parser.parse_args()
    
    cli = StateCLI(args.state)
    
    if args.command == 'status':
        print(cli.status())
    elif args.command == 'run':
        print(cli.run())
    elif args.command == 'blockers':
        print(cli.blockers())
    elif args.command == 'update':
        print(cli.update(args.phase_id, args.status))
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
