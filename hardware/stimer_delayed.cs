using System;
using Antmicro.Renode.Core;
using Antmicro.Renode.Peripherals;
using Antmicro.Renode.Peripherals.Bus;
using Antmicro.Renode.Peripherals.CPU;
namespace Antmicro.Renode.Peripherals.Miscellaneous
{
    // Single-shot stable-source candidate: delta sampled at write application (+2 edges).
    // Sampling order is a modeling assumption, not measured silicon; no STCFG transitions.
    public sealed class G2DelayedCompare : IDoubleWordPeripheral, IKnownSize
    {
        public G2DelayedCompare() { IRQ32=new GPIO(); IRQ40=new GPIO(); Reset(); }
        public GPIO IRQ32 { get; private set; }
        public GPIO IRQ40 { get; private set; }
        public long Size => 0x400;
        private uint counter, status, enable, source;
        private bool configured;
        private ulong edge, written, targetEdge;
        private uint target;
        private bool programmed, compareEnabled, delivered;
        public void EstablishStableSource(uint selection)
        {
            if(configured || selection<1 || selection>8) throw new ArgumentException("stable source");
            source=selection;configured=true;compareEnabled=true;
        }
        public void Edges(uint selection,uint count)
        {
            if(!configured || selection<1 || selection>8) throw new ArgumentException("unknown source");
            if(selection!=source) return;
            edge+=count;
            if(programmed && compareEnabled && !delivered && edge>=targetEdge+1) { status|=1;delivered=true; }
            ulong total=(ulong)counter+count;
            counter=(uint)total;
            if(total>uint.MaxValue) status|=0x100;
            Update();
        }
        private void Update()
        {
            IRQ32.Set((status&enable&1)!=0);
            IRQ40.Set((status&enable&0x100)!=0);
        }
        private void Reject(long offset)
        {
            Console.WriteLine("G2_TIMER_REJECT offset={0:X}",offset);
            throw new CpuAbortException("unqualified timer access");
        }
        public uint ReadDoubleWord(long offset)
        {
            if(offset==0 && configured) return source | (compareEnabled ? 0x100u : 0u);
            if(offset==0x20 && programmed && edge-written>=3) return target;
            if(offset==4) return counter;
            if(offset==0x100) return enable;
            if(offset==0x104) return status;
            Reject(offset);return 0;
        }
        public void WriteDoubleWord(long offset,uint value)
        {
            // Stable source, one compare channel, no STCFG transition while running.
            if(offset==0x20 && configured && !programmed && value>=4 && value<=0xfffffffd)
            {
                written=edge;targetEdge=edge+2+value;
                target=unchecked(counter+2+value);programmed=true;return;
            }
            if((value&~0x101u)!=0) { Reject(offset);return; }
            if(offset==0x100) enable=value;
            else if(offset==0x108) status&=~value;
            else if(offset==0x10c) status|=value;
            else { Reject(offset);return; }
            Update();
        }
        public void Reset() { counter=status=enable=source=0;configured=false;edge=written=targetEdge=0;target=0;programmed=compareEnabled=delivered=false;Update(); }
    }
}
