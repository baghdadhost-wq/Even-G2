using System;
using System.Collections.Generic;
using Antmicro.Renode.Peripherals;
using Antmicro.Renode.Peripherals.Bus;
using Antmicro.Renode.Peripherals.CPU;
namespace Antmicro.Renode.Peripherals.Miscellaneous
{
    // Isolated DR/FR stable-FIFO diagnostic, not a physical UART or FPC link.
    public sealed class G2UartPair : IDoubleWordPeripheral, IKnownSize
    {
        public long Size => 0x400;
        private readonly Queue<uint> tx = new Queue<uint>();
        private readonly Queue<uint> rx = new Queue<uint>();
        private bool configured, shiftBusy;
        private static readonly Dictionary<string,G2UartPair> endpoints=new Dictionary<string,G2UartPair>();
        private string pair; private uint side;
        public void JoinFixture(string name,uint role){
            if(pair!=null || String.IsNullOrEmpty(name)||role>1||endpoints.ContainsKey(name+":"+role))throw new ArgumentException("pair identity");
            pair=name;side=role;endpoints.Add(name+":"+role,this);
        }
        public void DeliverToPeer(){
            G2UartPair peer;
            if(pair==null||!configured||!endpoints.TryGetValue(pair+":"+(1-side),out peer)||!peer.configured)throw new ArgumentException("unpaired fixture");
            if(tx.Count>32-peer.rx.Count)throw new ArgumentException("RX capacity; no bytes moved");
            while(tx.Count!=0)peer.rx.Enqueue(tx.Dequeue());
        }
        private uint modem;
        public void EstablishStableFifo(uint lines, uint busy)
        {
            if(configured) throw new ArgumentException("already configured");
            ObserveLines(lines,busy);
            configured=true;
        }
        public void ObserveLines(uint lines,uint busy)
        {
            if(lines>7 || busy>1) throw new ArgumentException("line observation");
            modem=lines; shiftBusy=busy!=0;
        }
        public void SupplySequence(uint first,uint count)
        {
            if(!configured || count>32 || count>32-rx.Count || first>0xfff ||
                (count!=0 && first+count-1>0xfff)) throw new ArgumentException("RX observation");
            for(uint i=0;i<count;i++) rx.Enqueue(first+i);
        }
        public void ExpectTxSequence(uint first,uint count)
        {
            if(!configured || count!=tx.Count || first>255 ||
                (count!=0 && first+count-1>255)) throw new ArgumentException("TX count");
            uint i=0;
            foreach(uint word in tx)
                if(word!=first+i++) throw new ArgumentException("TX order");
            tx.Clear();
        }
        private void Reject(long offset)
        {
            Console.WriteLine("G2_UART_REJECT offset={0:X}",offset);
            throw new CpuAbortException("unqualified UART access");
        }
        public uint ReadDoubleWord(long offset)
        {
            if(configured && offset==0 && rx.Count!=0) return rx.Dequeue();
            if(configured && offset==0x18)
                return modem | ((tx.Count!=0 || shiftBusy)?8u:0u)
                    | (rx.Count==0?16u:0u) | (tx.Count==32?32u:0u)
                    | (rx.Count==32?64u:0u) | (tx.Count==0?128u:0u)
                    | (shiftBusy?256u:0u);
            Reject(offset);return 0;
        }
        public void WriteDoubleWord(long offset,uint value)
        {
            if(configured && offset==0 && value<=255 && tx.Count<32)
                {tx.Enqueue(value);return;}
            Reject(offset);
        }
        public void Reset()
        {
            tx.Clear();rx.Clear();configured=false;modem=0;shiftBusy=false;
        }
    }
}
